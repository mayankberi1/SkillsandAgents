# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Validated graph records and atomic writes. The caller supplies the driver."""

from __future__ import annotations

import hashlib
import math
import re
import unicodedata
import uuid
from dataclasses import asdict, dataclass
from dataclasses import field as dataclass_field
from datetime import UTC, datetime
from pathlib import Path

from memory_common import MemoryError, write_json

LINK_TYPES = {"DERIVES", "EXTENDS", "UPDATES", "SUPPORTS", "CONTRADICTS", "RELATED_TO"}
EXCLUDED_PATTERNS = [
    re.compile(r"\b(password|passwd|token|api[_ -]?key|secret)\b[:\s=]", re.IGNORECASE),
    re.compile(r"\b(?:\d[ -]?){13,19}\b"),
    re.compile(r"\b(?:sk-[\w-]{12,}|gh[pousr]_[\w]{12,}|eyJ[\w-]+\.[\w-]+\.[\w-]+)\b"),
    re.compile(r"-----BEGIN .*PRIVATE KEY-----"),
]
StoreError = MemoryError


@dataclass
class FactInput:
    fact_key: str
    fact: str
    # Older callers can supply these; storage folds them into fact text.
    what: str = ""
    why: str = ""
    who: str = ""
    when: str = ""
    how: str = ""
    confidence: float = 0.5
    # Singular references remain compatible; new callers use the lists below.
    parent_node_id: str = ""
    parent_fact_key: str = ""
    parent_node_ids: list[str] = dataclass_field(default_factory=list)
    parent_fact_keys: list[str] = dataclass_field(default_factory=list)


@dataclass
class RelationInput:
    from_fact_key: str = ""
    relation_with: str = ""
    relation_type: str = ""
    evidence: str = ""
    to_fact_key: str = ""


@dataclass
class ExistingRelationInput:
    from_node_id: str
    to_node_id: str
    relation_type: str
    evidence: str = ""


@dataclass
class SourceInput:
    harness: str
    conversation_id: str
    source_uri: str = ""
    event_time: str = ""


def _now() -> str:
    return datetime.now(UTC).isoformat()


def check_text(value: str, *, required: bool = False, limit: int = 2000) -> None:
    if (
        not isinstance(value, str)
        or len(value) > limit
        or (required and not value.strip())
    ):
        raise StoreError(
            "invalid_input: a text field is missing, too long, or has the wrong type."
        )
    if any(pattern.search(value) for pattern in EXCLUDED_PATTERNS):
        raise StoreError(
            "excluded_data: a field may contain a secret or payment number."
        )


def validate_fact(fact: FactInput) -> None:
    for key, value in asdict(fact).items():
        if key == "confidence":
            if (
                type(value) not in (int, float)
                or not math.isfinite(value)
                or not 0 <= value <= 1
            ):
                raise StoreError(
                    "invalid_input: confidence must be a finite number from 0 to 1."
                )
        elif key in {"parent_node_ids", "parent_fact_keys"}:
            check_parent_ids(value)
        else:
            check_text(value, required=key in {"fact_key", "fact"}, limit=2000)


def check_parent_ids(values) -> list[str]:
    if not isinstance(values, list):
        raise StoreError("invalid_hierarchy: parent references must be lists.")
    for value in values:
        check_text(value, required=True)
    return list(dict.fromkeys(values))


def _input_parents(fact) -> tuple[list[str], list[str]]:
    ids = check_parent_ids(
        fact.parent_node_ids + ([fact.parent_node_id] if fact.parent_node_id else [])
    )
    keys = check_parent_ids(
        fact.parent_fact_keys + ([fact.parent_fact_key] if fact.parent_fact_key else [])
    )
    return ids, keys


def _stored_parents(row) -> list[str]:
    return check_parent_ids(
        list(row.get("parent_node_ids") or [])
        + ([row["parent_node_id"]] if row.get("parent_node_id") else [])
    )


def _fact_identity(values: dict) -> str:
    from embedding_client import fact_text

    text = " ".join(unicodedata.normalize("NFC", fact_text(values)).split())
    return "v2:" + hashlib.sha256(text.encode()).hexdigest()


def validate_relations(relations: list[RelationInput], fact_keys: set[str]) -> None:
    seen = set()
    for relation in relations:
        for key, value in asdict(relation).items():
            check_text(value, required=key in {"relation_with", "relation_type"})
        if bool(relation.from_fact_key) == bool(relation.to_fact_key):
            raise StoreError(
                "invalid_relation: use exactly one of from_fact_key or to_fact_key."
            )
        new_key = relation.from_fact_key or relation.to_fact_key
        if relation.relation_type not in LINK_TYPES or new_key not in fact_keys:
            raise StoreError("invalid_relation: unknown fact key or relation type.")
        pair = (new_key, relation.relation_with)
        if pair in seen:
            raise StoreError(
                "invalid_relation: duplicate relation pair, including a reverse copy."
            )
        seen.add(pair)


def validate_capture(facts, relations, source, event_id) -> None:
    if not facts or len(facts) > 100 or len(relations) > 1000:
        raise StoreError(
            "invalid_input: provide 1 to 100 facts and at most 1000 relations."
        )
    for fact in facts:
        validate_fact(fact)
    keys = {fact.fact_key for fact in facts}
    if len(keys) != len(facts):
        raise StoreError("invalid_input: fact keys must be unique.")
    local_parents = {}
    for fact in facts:
        _, parent_keys = _input_parents(fact)
        if set(parent_keys) - keys:
            raise StoreError(
                "invalid_hierarchy: a parent fact key is not in this batch."
            )
        local_parents[fact.fact_key] = parent_keys

    finished = set()

    def visit(key, path):
        if key in path:
            raise StoreError(
                "invalid_hierarchy: parent references must not form a cycle."
            )
        if key in finished:
            return
        for parent in local_parents[key]:
            visit(parent, path | {key})
        finished.add(key)

    for key in local_parents:
        visit(key, set())
    validate_relations(relations, keys)
    for key, value in asdict(source).items():
        check_text(value, required=key in {"harness", "conversation_id"})
    check_text(event_id, required=True)
    if source.source_uri:
        from urllib.parse import urlsplit

        uri = urlsplit(source.source_uri)
        if (
            uri.username is not None
            or uri.password is not None
            or uri.query
            or uri.fragment
        ):
            raise StoreError(
                "excluded_data: source links must not contain credentials or query data."
            )
    if source.event_time:
        try:
            if datetime.fromisoformat(source.event_time).tzinfo is None:
                raise ValueError
        except ValueError as exc:
            raise StoreError(
                "invalid_input: event_time needs a date, time, and time zone."
            ) from exc


def validate_search_options(graph_depth, min_score) -> None:
    if graph_depth is not None and (type(graph_depth) is not int or graph_depth < 0):
        raise StoreError(
            "invalid_input: depth must be a nonnegative integer or omitted."
        )
    if min_score is not None and (
        type(min_score) not in (int, float)
        or not math.isfinite(min_score)
        or not 0 <= min_score <= 1
    ):
        raise StoreError(
            "invalid_input: min_score must be finite and between 0 and 1, or omitted."
        )


def validate_existing_relations(
    relations: list[ExistingRelationInput], harness: str, event_id: str
) -> None:
    check_text(harness, required=True)
    check_text(event_id, required=True)
    if not relations or len(relations) > 1000:
        raise StoreError("invalid_relation: provide 1 to 1000 relations.")
    seen = set()
    for relation in relations:
        for key, value in asdict(relation).items():
            check_text(value, required=key != "evidence")
        if (
            relation.relation_type not in LINK_TYPES
            or relation.from_node_id == relation.to_node_id
        ):
            raise StoreError("invalid_relation: unknown type or self link.")
        pair = tuple(sorted((relation.from_node_id, relation.to_node_id)))
        if pair in seen:
            raise StoreError(
                "invalid_relation: duplicate relation pair, including a reverse copy."
            )
        seen.add(pair)


def _save_relation(
    tx, from_id: str, to_id: str, relation_type: str, evidence: str
) -> tuple[str, bool]:
    existing = list(
        tx.run(
            f"MATCH (a:Memory {{node_id: $from_id}})-[r:{relation_type}]-(b:Memory {{node_id: $to_id}}) "
            "WHERE a.status IN ['active', 'superseded'] AND b.status IN ['active', 'superseded'] "
            "RETURN r.link_id AS link_id, startNode(r).node_id AS from_node_id",
            from_id=from_id,
            to_id=to_id,
        )
    )
    if any(row["from_node_id"] != from_id for row in existing):
        raise StoreError(
            "invalid_relation: a reverse link of this type already exists."
        )
    if existing:
        return existing[0]["link_id"], False
    link_id = str(uuid.uuid4())
    row = tx.run(
        "MATCH (a:Memory {node_id: $from_node_id}), (b:Memory {node_id: $to_node_id}) "
        "WHERE a.status IN ['active', 'superseded'] AND b.status IN ['active', 'superseded'] "
        f"CREATE (a)-[r:{relation_type}]->(b) "
        "SET r.link_id = $link_id, r.evidence = $evidence, r.created_on = $created "
        "FOREACH (_ IN CASE WHEN $updates THEN [1] ELSE [] END | SET b.status = 'superseded' REMOVE b.dedup_key) "
        "RETURN r.link_id AS id",
        from_node_id=from_id,
        to_node_id=to_id,
        link_id=link_id,
        evidence=evidence,
        created=_now(),
        updates=relation_type == "UPDATES",
    ).single()
    if not row:
        raise StoreError("invalid_relation: a node is missing or deleted.")
    return link_id, True


def _parent_row(tx, node_id):
    return tx.run(
        "MATCH (n:Memory {node_id: $id}) WHERE n.status IN ['active', 'superseded'] "
        "OPTIONAL MATCH (n)-[:HAS_PARENT]->(p:Memory) "
        "RETURN n.parent_node_id AS parent_node_id, collect(DISTINCT p.node_id) AS parent_node_ids",
        id=node_id,
    ).single()


def _set_parents(
    tx, node_id: str, parent_ids: list[str], *, merge: bool = False
) -> None:
    node = _parent_row(tx, node_id)
    if node is None:
        raise StoreError("invalid_hierarchy: the child node is missing or deleted.")
    parents = check_parent_ids((_stored_parents(node) if merge else []) + parent_ids)
    colors = {}
    stack = [(parent, False) for parent in parents]
    while stack:
        ancestor, leaving = stack.pop()
        if ancestor == node_id:
            raise StoreError(
                "invalid_hierarchy: parent references must not form a cycle."
            )
        if leaving:
            colors[ancestor] = 2
            continue
        if colors.get(ancestor) == 2:
            continue
        if colors.get(ancestor) == 1:
            raise StoreError(
                "invalid_hierarchy: parent references must not form a cycle."
            )
        row = _parent_row(tx, ancestor)
        if row is None:
            raise StoreError("invalid_hierarchy: a parent is missing or deleted.")
        colors[ancestor] = 1
        stack.append((ancestor, True))
        stack.extend((parent, False) for parent in _stored_parents(row))
    tx.run(
        "MATCH (n:Memory {node_id: $id}) OPTIONAL MATCH (n)-[old:HAS_PARENT]->() "
        "DELETE old REMOVE n.parent_node_id "
        "WITH DISTINCT n UNWIND $parents AS parent_id "
        "MATCH (p:Memory {node_id: parent_id}) MERGE (n)-[:HAS_PARENT]->(p)",
        id=node_id,
        parents=parents,
    ).consume()


_CONTEXT_QUERY = (
    "OPTIONAL MATCH (node)-[:HAS_PARENT]->(p:Memory) "
    "WITH node, score, collect(DISTINCT p.node_id) AS parent_node_ids "
    "OPTIONAL MATCH (node)-[:SUPPORTED_BY]->(s:SourceRef) "
    "WITH node, score, parent_node_ids, collect(DISTINCT properties(s)) AS sources "
    "OPTIONAL MATCH (node)-[r]-(other:Memory) WHERE other.status <> 'deleted' AND type(r) <> 'HAS_PARENT' "
    "RETURN properties(node) AS node, parent_node_ids, score, sources, "
    "[link IN collect({relation_with: other.node_id, relation_type: type(r), evidence: r.evidence, "
    "from_node_id: startNode(r).node_id, to_node_id: endNode(r).node_id}) "
    "WHERE link.relation_with IS NOT NULL] AS relations ORDER BY score DESC"
)
_HIERARCHY_FIELDS = (
    "WITH DISTINCT n OPTIONAL MATCH (n)-[:HAS_PARENT]->(p:Memory) "
    "RETURN n.node_id AS node_id, n.parent_node_id AS parent_node_id, "
    "collect(DISTINCT p.node_id) AS parent_node_ids, n.status AS status"
)


def _node_results(rows, generation: str) -> list[dict]:
    from embedding_client import DETAIL_FIELDS, fact_text

    result = []
    for row in rows:
        stored = dict(row["node"])
        parents = _stored_parents(
            {
                **stored,
                "parent_node_ids": row.get(
                    "parent_node_ids", stored.get("parent_node_ids", [])
                ),
            }
        )
        result.append(
            {
                **{
                    key: value
                    for key, value in stored.items()
                    if key not in {*DETAIL_FIELDS, "parent_node_id", "parent_node_ids"}
                    and not key.startswith("vector_")
                },
                "fact": fact_text(stored),
                "parent_node_ids": parents,
                "vector": stored.get(vector_property(generation)),
                "score": row["score"],
                "sources": row["sources"],
                "relations": row["relations"],
            }
        )
    return result


def vector_property(generation: str) -> str:
    if not isinstance(generation, str) or not re.fullmatch(
        r"gen_[a-f0-9]{32}", generation
    ):
        raise StoreError("invalid_generation: use a generated vector-set ID.")
    return "vector_" + generation


def _lock(tx) -> dict:
    return dict(
        tx.run(
            "MERGE (s:MemoryState {id: 'memory'}) "
            "ON CREATE SET s.revision = 0 "
            "SET s.revision = s.revision + 1 RETURN properties(s) AS state"
        ).single()["state"]
    )


class MemoryStore:
    def __init__(self, driver) -> None:
        self._driver = driver

    def close(self) -> None:
        self._driver.close()

    def _session(self):
        return self._driver.session()

    def ensure_schema(self) -> None:
        with self._session() as session:
            for label, field in (
                ("Memory", "node_id"),
                ("Memory", "dedup_key"),
                ("MemoryState", "id"),
                ("EmbeddingGeneration", "generation"),
                ("SourceRef", "source_ref"),
            ):
                session.run(
                    f"CREATE CONSTRAINT IF NOT EXISTS FOR (n:{label}) REQUIRE n.{field} IS UNIQUE"
                ).consume()
            session.run(
                "CREATE INDEX IF NOT EXISTS FOR (n:Memory) ON (n.parent_node_id)"
            ).consume()
            for label in ("CaptureEvent", "LinkEvent"):
                session.run(
                    f"CREATE CONSTRAINT IF NOT EXISTS FOR (e:{label}) "
                    "REQUIRE (e.harness, e.event_id) IS UNIQUE"
                ).consume()

    def ensure_vector_index(self, generation: str, size: int) -> None:
        prop = vector_property(generation)
        if type(size) is not int or not 1 <= size <= 4096:
            raise StoreError("invalid_vector: unsupported vector size.")
        name = "memory_" + generation
        with self._session() as session:
            session.run(
                f"CREATE VECTOR INDEX {name} IF NOT EXISTS FOR (n:Memory) ON (n.{prop}) "
                "OPTIONS {indexConfig: {`vector.dimensions`: $size, `vector.similarity_function`: 'cosine'}}",
                size=size,
            ).consume()
            row = session.run(
                "SHOW INDEXES YIELD name, type, labelsOrTypes, properties, options "
                "WHERE name = $name RETURN type, labelsOrTypes, properties, options",
                name=name,
            ).single()
            if (
                not row
                or row["type"] != "VECTOR"
                or row["labelsOrTypes"] != ["Memory"]
                or row["properties"] != [prop]
                or row["options"]["indexConfig"].get("vector.dimensions") != size
            ):
                raise StoreError(
                    "invalid_index: the existing vector index does not match this profile."
                )
            session.run("CALL db.awaitIndex($name, 120)", name=name).consume()

    def profile(
        self, fallback: dict | None = None, *, pending: dict | None = None
    ) -> dict:
        with self._session() as session:
            row = session.run(
                "MATCH (s:MemoryState {id: 'memory'}) "
                "MATCH (g:EmbeddingGeneration {generation: s.active_generation}) "
                "RETURN properties(g) AS profile"
            ).single()
        profile = dict(row["profile"]) if row else dict(pending or fallback or {})
        if not profile:
            raise StoreError("embedding_unconfigured: set an endpoint and model.")
        vector_property(profile.get("generation"))
        return profile

    def save_nodes(self, facts, relations, source, event_id, vectors, profile) -> dict:
        validate_capture(facts, relations, source, event_id)
        from embedding_client import (
            DETAIL_FIELDS,
            TEMPLATE_VERSION,
            _check_vector,
            fact_text,
        )

        if profile.get("template_version") != TEMPLATE_VERSION:
            raise StoreError(
                "reembed_required: rebuild embeddings before saving fact-text records."
            )

        if set(vectors) != {fact.fact_key for fact in facts}:
            raise StoreError("invalid_vector: each fact needs exactly one vector.")
        if any(len(_check_vector(v)) != profile["size"] for v in vectors.values()):
            raise StoreError("invalid_vector: vector size does not match the profile.")
        prop = vector_property(profile["generation"])

        def save(tx):
            state = _lock(tx)
            existing = tx.run(
                "MATCH (e:CaptureEvent {harness: $harness, event_id: $event_id}) "
                "RETURN e.fact_ids AS fact_ids",
                harness=source.harness,
                event_id=event_id,
            ).single()
            if existing:
                return {"status": "duplicate", "fact_ids": {}}
            if (
                state.get("active_generation", profile["generation"])
                != profile["generation"]
            ):
                raise StoreError(
                    "profile_changed: retry with the active embedding model."
                )
            for relation in relations:
                row = tx.run(
                    "MATCH (n:Memory {node_id: $id}) RETURN n.status AS status",
                    id=relation.relation_with,
                ).single()
                if not row or row["status"] not in {"active", "superseded"}:
                    raise StoreError(
                        "invalid_relation: existing node is missing or deleted."
                    )
            stored = tx.run(
                "MATCH (g:EmbeddingGeneration {generation: $generation}) RETURN properties(g) AS profile",
                generation=profile["generation"],
            ).single()
            if stored and any(
                stored["profile"].get(key) != profile.get(key)
                for key in (
                    "base_url",
                    "model",
                    "size",
                    "template_version",
                    "api_key_ref",
                )
            ):
                raise StoreError(
                    "profile_changed: embedding metadata differs; rebuild before saving."
                )
            tx.run(
                "MERGE (g:EmbeddingGeneration {generation: $generation}) SET g += $profile",
                generation=profile["generation"],
                profile=profile,
            ).consume()
            ids = {}
            known = {}
            legacy = None
            sourced = set()
            created = 0
            skipped_self_links = 0
            for fact in facts:
                values = asdict(fact)
                key = _fact_identity(values)
                node_id = known.get(key)
                if not node_id:
                    match = tx.run(
                        "MATCH (n:Memory {dedup_key: $key}) WHERE n.status = 'active' "
                        "RETURN n.node_id AS node_id",
                        key=key,
                    ).single()
                    if match:
                        node_id = match["node_id"]
                    else:
                        if legacy is None:
                            rows = tx.run(
                                "MATCH (n:Memory) WHERE n.status = 'active' AND (n.dedup_key IS NULL OR NOT (n.dedup_key STARTS WITH 'v2:')) "
                                "RETURN properties(n) AS node"
                            )
                            legacy = {}
                            for row in sorted(
                                (dict(r["node"]) for r in rows),
                                key=lambda n: (n.get("created_on", ""), n["node_id"]),
                            ):
                                legacy.setdefault(_fact_identity(row), row["node_id"])
                        node_id = legacy.get(key)
                        if node_id:
                            tx.run(
                                "MATCH (n:Memory {node_id: $id}) SET n.dedup_key = $key",
                                id=node_id,
                                key=key,
                            ).consume()
                        else:
                            node_id = str(uuid.uuid4())
                            values["fact"] = fact_text(values)
                            for name in (
                                "fact_key",
                                "parent_fact_key",
                                "parent_node_id",
                                "parent_fact_keys",
                                "parent_node_ids",
                                *DETAIL_FIELDS,
                            ):
                                values.pop(name)
                            values.update(
                                node_id=node_id,
                                created_on=_now(),
                                status="active",
                                dedup_key=key,
                            )
                            values[prop] = vectors[fact.fact_key]
                            tx.run(
                                "CREATE (n:Memory) SET n = $values", values=values
                            ).consume()
                            created += 1
                    known[key] = node_id
                ids[fact.fact_key] = node_id
                if node_id in sourced:
                    continue
                source_values = asdict(source)
                source_values.update(
                    source_ref=str(uuid.uuid4()),
                    created_on=_now(),
                    availability="available",
                )
                tx.run(
                    "MATCH (n:Memory {node_id: $id}) CREATE (s:SourceRef) SET s = $source "
                    "CREATE (n)-[:SUPPORTED_BY]->(s)",
                    id=node_id,
                    source=source_values,
                ).consume()
                sourced.add(node_id)
            for fact in facts:
                parent_ids, parent_keys = _input_parents(fact)
                parents = check_parent_ids(
                    parent_ids + [ids[key] for key in parent_keys]
                )
                if parents:
                    _set_parents(tx, ids[fact.fact_key], parents, merge=True)
            for relation in relations:
                new_id = ids[relation.from_fact_key or relation.to_fact_key]
                from_id, to_id = (
                    (new_id, relation.relation_with)
                    if relation.from_fact_key
                    else (relation.relation_with, new_id)
                )
                if from_id == to_id:
                    skipped_self_links += 1
                    continue
                _save_relation(
                    tx, from_id, to_id, relation.relation_type, relation.evidence
                )
            tx.run(
                "CREATE (e:CaptureEvent {harness: $harness, event_id: $event, status: 'saved', "
                "created_on: $created})",
                harness=source.harness,
                event=event_id,
                created=_now(),
            ).consume()
            tx.run(
                "MATCH (s:MemoryState {id: 'memory'}) SET s.active_generation = $generation",
                generation=profile["generation"],
            ).consume()
            return {
                "status": "saved",
                "fact_ids": ids,
                "created": created,
                "reused": len(facts) - created,
                "skipped_self_links": skipped_self_links,
            }

        with self._session() as session:
            return session.execute_write(save)

    def link_nodes(
        self, relations: list[ExistingRelationInput], harness: str, event_id: str
    ) -> dict:
        validate_existing_relations(relations, harness, event_id)

        def link(tx):
            _lock(tx)
            previous = tx.run(
                "MATCH (e:LinkEvent {harness: $harness, event_id: $event_id}) RETURN e.link_ids AS link_ids",
                harness=harness,
                event_id=event_id,
            ).single()
            if previous:
                return {"status": "duplicate", "link_ids": list(previous["link_ids"])}
            ids = []
            created = 0
            for relation in relations:
                link_id, was_created = _save_relation(
                    tx,
                    relation.from_node_id,
                    relation.to_node_id,
                    relation.relation_type,
                    relation.evidence,
                )
                ids.append(link_id)
                created += int(was_created)
            tx.run(
                "CREATE (e:LinkEvent {harness: $harness, event_id: $event_id, link_ids: $ids, "
                "status: 'saved', created_on: $created_on})",
                harness=harness,
                event_id=event_id,
                ids=ids,
                created_on=_now(),
            ).consume()
            return {
                "status": "saved",
                "link_ids": ids,
                "created": created,
                "reused": len(ids) - created,
            }

        with self._session() as session:
            return session.execute_write(link)

    def snapshot(self) -> tuple[int, list[dict]]:
        def read(tx):
            state = tx.run(
                "MATCH (s:MemoryState {id: 'memory'}) RETURN s.revision AS revision"
            ).single()
            rows = tx.run(
                "MATCH (n:Memory) WHERE n.status <> 'deleted' RETURN properties(n) AS node"
            )
            return (
                state["revision"] if state else 0,
                [dict(row["node"]) for row in rows],
            )

        with self._session() as session:
            return session.execute_read(read)

    def replace_vectors(
        self, revision: int, rows: list[dict], vectors: list[list[float]], profile: dict
    ) -> None:
        from embedding_client import _check_vector

        if len(rows) != len(vectors) or any(
            len(_check_vector(v)) != profile["size"] for v in vectors
        ):
            raise StoreError("invalid_vector: incomplete new vector set.")
        prop = vector_property(profile["generation"])

        def replace(tx):
            state = _lock(tx)
            if state["revision"] != revision + 1:
                raise StoreError(
                    "memory_changed: retry the rebuild; old vectors remain active."
                )
            for row, vector in zip(rows, vectors, strict=True):
                result = tx.run(
                    f"MATCH (n:Memory {{node_id: $id}}) WHERE n.status <> 'deleted' "
                    f"SET n.{prop} = $vector RETURN n.node_id AS id",
                    id=row["node_id"],
                    vector=vector,
                ).single()
                if not result:
                    raise StoreError("memory_changed: retry the rebuild.")
            tx.run(
                "CREATE (g:EmbeddingGeneration) SET g = $profile", profile=profile
            ).consume()
            tx.run(
                "MATCH (s:MemoryState {id: 'memory'}) SET s.active_generation = $generation",
                generation=profile["generation"],
            ).consume()

        with self._session() as session:
            session.execute_write(replace)

    def find(self, query_vector, limit: int, generation: str) -> list[dict]:
        vector_property(generation)
        if type(limit) is not int or not 1 <= limit <= 1000:
            raise StoreError("invalid_input: limit must be from 1 to 1000.")
        with self._session() as session:
            rows = session.run(
                "CALL db.index.vector.queryNodes($index, $limit, $vector) YIELD node, score "
                "WHERE node.status = 'active' " + _CONTEXT_QUERY,
                index="memory_" + generation,
                limit=limit,
                vector=query_vector,
            )
            return _node_results(rows, generation)

    def set_parent(self, node_id: str, parent_node_id: str) -> dict:
        check_text(parent_node_id, required=True)
        result = self.set_parents(node_id, [parent_node_id])
        return {**result, "parent_node_id": parent_node_id}

    def set_parents(self, node_id: str, parent_node_ids: list[str]) -> dict:
        check_text(node_id, required=True)
        parents = check_parent_ids(parent_node_ids)
        if node_id in parents:
            raise StoreError("invalid_hierarchy: a node cannot be its own parent.")

        def save(tx):
            _lock(tx)
            _set_parents(tx, node_id, parents)
            return {"status": "saved", "node_id": node_id, "parent_node_ids": parents}

        with self._session() as session:
            return session.execute_write(save)

    def search_context(
        self,
        query_vector,
        limit: int,
        generation: str,
        graph_depth: int | None = None,
        min_score: float | None = None,
    ) -> list[dict]:
        validate_search_options(graph_depth, min_score)
        seeds = [
            node
            for node in self.find(query_vector, limit, generation)
            if min_score is None or node["score"] >= min_score
        ]
        if not seeds:
            return []
        seed_ids = {n["node_id"] for n in seeds}
        nodes = {n["node_id"]: n for n in seeds}
        roles = {node_id: {"seed"} for node_id in nodes}
        down_distance = dict.fromkeys(seed_ids, 0)
        with self._session() as session:
            # Each frontier starts from seeds. Ancestors never become downward starts.
            frontier = set(seed_ids)
            seen = set(frontier)
            depth = 0
            while frontier and (graph_depth is None or depth < graph_depth):
                rows = session.run(
                    "MATCH (parent:Memory) WHERE parent.node_id IN $ids "
                    "MATCH (n:Memory)-[:HAS_PARENT]->(parent) WHERE n.status = 'active' "
                    + _HIERARCHY_FIELDS
                    + " UNION MATCH (n:Memory) WHERE n.parent_node_id IN $ids AND n.status = 'active' "
                    + _HIERARCHY_FIELDS,
                    ids=sorted(frontier),
                )
                next_frontier = set()
                for row in rows:
                    node = dict(row)
                    node_id = node["node_id"]
                    if node_id in seen:
                        continue
                    seen.add(node_id)
                    nodes.setdefault(node_id, node)
                    roles.setdefault(node_id, set()).add("descendant")
                    down_distance[node_id] = depth + 1
                    next_frontier.add(node_id)
                frontier = next_frontier
                depth += 1
            frontier = set(seed_ids)
            seen = set(frontier)
            depth = 0
            while frontier and (graph_depth is None or depth < graph_depth):
                parents = (
                    {
                        parent
                        for node_id in frontier
                        for parent in _stored_parents(nodes[node_id])
                    }
                    - {None, ""}
                    - seen
                )
                if not parents:
                    break
                rows = session.run(
                    "MATCH (n:Memory) WHERE n.node_id IN $ids AND n.status IN ['active', 'superseded'] "
                    + _HIERARCHY_FIELDS,
                    ids=sorted(parents),
                )
                frontier = set()
                for row in rows:
                    node = dict(row)
                    node_id = node["node_id"]
                    seen.add(node_id)
                    nodes.setdefault(node_id, node)
                    roles.setdefault(node_id, set()).add("ancestor")
                    frontier.add(node_id)
                depth += 1
            loaded = _node_results(
                session.run(
                    "MATCH (node:Memory) WHERE node.node_id IN $ids AND node.status IN ['active', 'superseded'] "
                    "WITH node, 0.0 AS score " + _CONTEXT_QUERY,
                    ids=list(nodes),
                ),
                generation,
            )
            records = {node["node_id"]: node for node in loaded}
            link_types = LINK_TYPES - {"RELATED_TO"}
            related = set()
            for node_id, distance in down_distance.items():
                if graph_depth is not None and distance >= graph_depth:
                    continue
                for link in records.get(node_id, {}).get("relations", []):
                    if link["relation_type"] in link_types:
                        related.add(link["relation_with"])
            related -= set(nodes)
            if related:
                extra = _node_results(
                    session.run(
                        "MATCH (node:Memory) WHERE node.node_id IN $ids AND node.status IN ['active', 'superseded'] "
                        "WITH node, 0.0 AS score " + _CONTEXT_QUERY,
                        ids=sorted(related),
                    ),
                    generation,
                )
                for node in extra:
                    records[node["node_id"]] = node
                    roles[node["node_id"]] = {"linked"}
            scores = {}
            for node in seeds:
                scores[node["node_id"]] = max(
                    scores.get(node["node_id"], 0.0), node["score"]
                )
            result = []
            for node_id, node_roles in roles.items():
                if node_id not in records:
                    continue
                node = records[node_id]
                result.append(
                    {
                        **{
                            key: value
                            for key, value in node.items()
                            if not key.startswith("vector")
                        },
                        "score": scores.get(node_id),
                        "context_roles": sorted(node_roles),
                        "relations": [
                            link
                            for link in node["relations"]
                            if link["relation_type"] in link_types
                            and link["relation_with"] in records
                        ],
                    }
                )
            return result

    def remove_links(
        self, relation_type: str, node_ids: list[str] | None = None
    ) -> dict:
        check_text(relation_type, required=True, limit=30)
        if relation_type not in LINK_TYPES:
            raise StoreError(
                "invalid_relation: select a known fact-link type to remove."
            )

        if node_ids is not None:
            if not isinstance(node_ids, list) or len(node_ids) < 2:
                raise StoreError(
                    "invalid_input: supply at least two distinct node IDs or omit the node list."
                )
            for node_id in node_ids:
                check_text(node_id, required=True)
            if len(set(node_ids)) != len(node_ids):
                raise StoreError("invalid_input: node IDs must be distinct.")

        def remove(tx):
            _lock(tx)
            row = tx.run(
                f"MATCH (a:Memory)-[r:{relation_type}]->(b:Memory) "
                "WHERE $node_ids IS NULL OR (a.node_id IN $node_ids AND b.node_id IN $node_ids) "
                "DELETE r RETURN count(*) AS removed",
                node_ids=node_ids,
            ).single()
            return {"status": "removed", "removed": row["removed"]}

        with self._session() as session:
            return session.execute_write(remove)

    def delete(self, node_id: str) -> None:
        check_text(node_id, required=True)

        def remove(tx):
            _lock(tx)
            row = tx.run(
                "MATCH (n:Memory {node_id: $id}) SET n = {node_id: $id, status: 'deleted'} "
                "WITH n OPTIONAL MATCH (n)-[r]-() DELETE r RETURN DISTINCT n.node_id AS id",
                id=node_id,
            ).single()
            if not row:
                raise StoreError("not_found: no such memory node.")
            tx.run(
                "MATCH (s:SourceRef) WHERE NOT EXISTS { MATCH (:Memory)-[:SUPPORTED_BY]->(s) } "
                "DELETE s"
            ).consume()

        with self._session() as session:
            session.execute_write(remove)

    def set_source_availability(self, source_ref: str, availability: str) -> None:
        check_text(source_ref, required=True)
        if availability not in {"available", "unavailable"}:
            raise StoreError("invalid_input: unknown source state.")

        def update(tx):
            _lock(tx)
            row = tx.run(
                "MATCH (s:SourceRef {source_ref: $id}) SET s.availability = $availability "
                "RETURN s.source_ref AS id",
                id=source_ref,
                availability=availability,
            ).single()
            if not row:
                raise StoreError("not_found: no such source.")

        with self._session() as session:
            session.execute_write(update)

    def export(self, destination: str, *, overwrite: bool = False) -> int:
        def read(tx):
            result = {}
            queries = {
                "nodes": "MATCH (n:Memory) WHERE n.status <> 'deleted' RETURN properties(n) AS item",
                "links": "MATCH (a:Memory)-[r]->(b:Memory) WHERE a.status <> 'deleted' AND b.status <> 'deleted' "
                "RETURN {from_node: a.node_id, to_node: b.node_id, type: type(r), data: properties(r)} AS item",
                "sources": "MATCH (n:Memory)-[:SUPPORTED_BY]->(s:SourceRef) WHERE n.status <> 'deleted' "
                "RETURN {node_id: n.node_id, source: properties(s)} AS item",
                "markers": "MATCH (e:CaptureEvent) RETURN properties(e) AS item",
                "link_markers": "MATCH (e:LinkEvent) RETURN properties(e) AS item",
                "generations": "MATCH (g:EmbeddingGeneration) RETURN properties(g) AS item",
                "state": "MATCH (s:MemoryState) RETURN properties(s) AS item",
            }
            for key, query in queries.items():
                result[key] = [dict(row["item"]) for row in tx.run(query)]
            return result

        with self._session() as session:
            result = session.execute_read(read)
        write_json(Path(destination), result, overwrite=overwrite)
        return len(result["nodes"])
