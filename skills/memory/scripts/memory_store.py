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
from datetime import UTC, date, datetime
from pathlib import Path

from memory_common import MemoryError, write_json

LINK_TYPES = {"DERIVES", "EXTENDS", "UPDATES", "SUPPORTS", "CONTRADICTS"}
EXCLUDED_PATTERNS = [
    # Only block actual secrets, not financial numbers
    re.compile(r"\b(password|passwd|token|api[_ -]?key|secret)\b[:\s=]", re.IGNORECASE),
    re.compile(r"\b(one[_ -]?time[_ -]?code|otp|verification[_ -]?code)\b[:\s=]", re.IGNORECASE),
    re.compile(r"\b(token|access[_ -]?token|refresh[_ -]?token)\b[:\s=]", re.IGNORECASE),
    re.compile(r"\b(one[_ -]?time[_ -]?code|otp|verification[_ -]?code)\b[:\s=]", re.IGNORECASE),
    re.compile(r"-----BEGIN .*PRIVATE KEY-----"),
    # Block common API key patterns (but not financial numbers)
    re.compile(r"\bsk-[\w-]{20,}\b"),  # OpenAI-style keys
    re.compile(r"\bgh[pousr]_[\w]{36,}\b"),  # GitHub tokens
    re.compile(r"\beyj[\w-]+\.[\w-]+\.[\w-]+\b"),  # JWT tokens
]
StoreError = MemoryError


@dataclass
class FactInput:
    fact_key: str
    fact: str
    confidence: float = 0.5
    fact_date: str = ""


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
            "excluded_data: a field may contain a secret, password, API key, or authentication token."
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
        else:
            check_text(value, required=key in {"fact_key", "fact"}, limit=2000)
    validate_fact_date(fact.fact_date)


def validate_fact_date(value: str) -> None:
    check_text(value, limit=40)
    if not value:
        return
    try:
        date.fromisoformat(value)
    except ValueError:
        try:
            datetime.fromisoformat(value)
        except ValueError as exc:
            raise StoreError(
                "invalid_input: fact_date must be an ISO 8601 date, date-time, or empty text."
            ) from exc


def _fact_identity(values: dict) -> str:
    from embedding_client import fact_text

    text = " ".join(unicodedata.normalize("NFC", fact_text(values)).split())
    return "v2:" + hashlib.sha256(text.encode()).hexdigest()


def _merge_fact_date(saved: str, proposed: str) -> str:
    if saved and proposed and saved != proposed:
        raise StoreError(
            "fact_date_conflict: the saved fact has a different event date."
        )
    return saved or proposed


def _resolve_fact(tx, fact, vector, prop, known, known_dates):
    from embedding_client import fact_text

    values = asdict(fact)
    key = _fact_identity(values)
    node_id = known.get(key)
    created = False
    if node_id:
        fact_date = _merge_fact_date(known_dates[key], fact.fact_date)
        if fact_date != known_dates[key]:
            tx.run(
                "MATCH (n:Memory {node_id: $id}) SET n.fact_date = $fact_date",
                id=node_id,
                fact_date=fact_date,
            ).consume()
    else:
        match = tx.run(
            "MATCH (n:Memory {dedup_key: $key}) WHERE n.status = 'active' "
            "RETURN n.node_id AS node_id, coalesce(n.fact_date, '') AS fact_date, "
            "n.fact_date IS NULL AS missing_date",
            key=key,
        ).single()
        if match:
            node_id = match["node_id"]
            fact_date = _merge_fact_date(match["fact_date"], fact.fact_date)
            if fact_date != match["fact_date"] or match["missing_date"]:
                tx.run(
                    "MATCH (n:Memory {node_id: $id}) SET n.fact_date = $fact_date",
                    id=node_id,
                    fact_date=fact_date,
                ).consume()
        else:
            node_id = str(uuid.uuid4())
            values["fact"] = fact_text(values)
            values.pop("fact_key")
            values.update(
                node_id=node_id,
                created_on=_now(),
                status="active",
                dedup_key=key,
            )
            values[prop] = vector
            tx.run("CREATE (n:Memory) SET n = $values", values=values).consume()
            fact_date = fact.fact_date
            created = True
        known[key] = node_id
        known_dates[key] = fact_date
    return node_id, created


def validate_relations(relations: list[RelationInput], fact_keys: set[str]) -> None:
    seen = set()
    for relation in relations:
        for key, value in asdict(relation).items():
            check_text(value, required=key == "relation_type")
        from_key, to_key, saved_id = (
            relation.from_fact_key,
            relation.to_fact_key,
            relation.relation_with,
        )
        if (bool(from_key) + bool(to_key) + bool(saved_id)) != 2:
            raise StoreError("invalid_relation: select two endpoints.")
        if relation.relation_type not in LINK_TYPES or (
            {from_key, to_key} - {""} - fact_keys
        ):
            raise StoreError("invalid_relation: unknown fact key or relation type.")
        pair = frozenset(
            (
                f"key:{from_key}" if from_key else f"id:{saved_id}",
                f"key:{to_key}" if to_key else f"id:{saved_id}",
            )
        )
        if len(pair) != 2:
            raise StoreError("invalid_relation: a fact cannot link to itself.")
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


def validate_insert_node(
    fact,
    from_node_id: str,
    to_node_id: str,
    old_relation_type: str,
    from_relation_type: str,
    from_evidence: str,
    to_relation_type: str,
    to_evidence: str,
    source,
    event_id: str,
) -> None:
    validate_capture([fact], [], source, event_id)
    for node_id in (from_node_id, to_node_id):
        check_text(node_id, required=True)
    if from_node_id == to_node_id:
        raise StoreError("invalid_relation: the old link cannot be a self link.")
    if any(
        relation_type not in LINK_TYPES
        for relation_type in (
            old_relation_type,
            from_relation_type,
            to_relation_type,
        )
    ):
        raise StoreError("invalid_relation: unknown fact-link type.")
    check_text(from_evidence)
    check_text(to_evidence)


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


_CONTEXT_QUERY = (
    "OPTIONAL MATCH (s:SourceRef) WHERE s.memory_node_id = node.node_id "
    "WITH node, score, collect(DISTINCT properties(s)) AS sources "
    "OPTIONAL MATCH (node)-[r]-(other:Memory) WHERE other.status <> 'deleted' AND type(r) IN $link_types "
    "RETURN properties(node) AS node, score, sources, "
    "[link IN collect({relation_with: other.node_id, relation_type: type(r), evidence: r.evidence, "
    "from_node_id: startNode(r).node_id, to_node_id: endNode(r).node_id}) "
    "WHERE link.relation_with IS NOT NULL] AS relations ORDER BY score DESC"
)


def _node_results(rows, generation: str) -> list[dict]:
    from embedding_client import fact_text

    result = []
    for row in rows:
        stored = dict(row["node"])
        result.append(
            {
                **{
                    key: value
                    for key, value in stored.items()
                    if not key.startswith("vector_")
                },
                "fact_date": stored.get("fact_date", ""),
                "fact": fact_text(stored),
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
            TEMPLATE_VERSION,
            _check_vector,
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
                if not relation.relation_with:
                    continue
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
            known_dates = {}
            sourced = set()
            created = 0
            skipped_self_links = 0
            for fact in facts:
                node_id, was_created = _resolve_fact(
                    tx,
                    fact,
                    vectors[fact.fact_key],
                    prop,
                    known,
                    known_dates,
                )
                created += int(was_created)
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
                    "MATCH (n:Memory {node_id: $id}) CREATE (s:SourceRef) "
                    "SET s = $source, s.memory_node_id = n.node_id",
                    id=node_id,
                    source=source_values,
                ).consume()
                sourced.add(node_id)
            for relation in relations:
                from_id = (
                    ids[relation.from_fact_key]
                    if relation.from_fact_key
                    else relation.relation_with
                )
                to_id = (
                    ids[relation.to_fact_key]
                    if relation.to_fact_key
                    else relation.relation_with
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

    def insert_node(
        self,
        fact,
        from_node_id: str,
        to_node_id: str,
        old_relation_type: str,
        from_relation_type: str,
        from_evidence: str,
        to_relation_type: str,
        to_evidence: str,
        source,
        event_id: str,
        vector: list[float],
        profile: dict,
    ) -> dict:
        validate_insert_node(
            fact,
            from_node_id,
            to_node_id,
            old_relation_type,
            from_relation_type,
            from_evidence,
            to_relation_type,
            to_evidence,
            source,
            event_id,
        )
        from embedding_client import TEMPLATE_VERSION, _check_vector

        if profile.get("template_version") != TEMPLATE_VERSION:
            raise StoreError(
                "reembed_required: rebuild embeddings before saving fact-text records."
            )
        vector = _check_vector(vector)
        if len(vector) != profile.get("size"):
            raise StoreError("invalid_vector: vector size does not match the profile.")
        prop = vector_property(profile["generation"])

        def insert(tx):
            state = _lock(tx)
            previous = tx.run(
                "MATCH (e:CaptureEvent {harness: $harness, event_id: $event_id}) "
                "RETURN e.fact_ids AS fact_ids",
                harness=source.harness,
                event_id=event_id,
            ).single()
            if previous:
                return {"status": "duplicate", "fact_ids": {}}
            if (
                state.get("active_generation", profile["generation"])
                != profile["generation"]
            ):
                raise StoreError(
                    "profile_changed: retry with the active embedding model."
                )
            stored_profile = tx.run(
                "MATCH (g:EmbeddingGeneration {generation: $generation}) "
                "RETURN properties(g) AS profile",
                generation=profile["generation"],
            ).single()
            if stored_profile and any(
                stored_profile["profile"].get(key) != profile.get(key)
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
            old_links = list(
                tx.run(
                    f"MATCH (a:Memory {{node_id: $from_id}})-[r:{old_relation_type}]->"
                    "(b:Memory {node_id: $to_id}) "
                    "WHERE a.status IN ['active', 'superseded'] "
                    "AND b.status IN ['active', 'superseded'] "
                    "RETURN r.link_id AS link_id LIMIT 2",
                    from_id=from_node_id,
                    to_id=to_node_id,
                )
            )
            if len(old_links) != 1 or not old_links[0]["link_id"]:
                raise StoreError(
                    "invalid_relation: the exact directed link is missing or ambiguous."
                )
            old_link_id = old_links[0]["link_id"]
            known = {}
            known_dates = {}
            node_id, created = _resolve_fact(tx, fact, vector, prop, known, known_dates)
            if node_id in {from_node_id, to_node_id}:
                raise StoreError("invalid_relation: inserted fact matches an endpoint.")
            source_values = asdict(source)
            source_values.update(
                source_ref=str(uuid.uuid4()),
                created_on=_now(),
                availability="available",
            )
            source_result = tx.run(
                "MATCH (n:Memory {node_id: $id}) CREATE (s:SourceRef) "
                "SET s = $source, s.memory_node_id = n.node_id "
                "RETURN s.source_ref AS source_ref",
                id=node_id,
                source=source_values,
            ).single()
            if not source_result:
                raise StoreError("invalid_relation: the inserted fact is unavailable.")
            first_id, first_created = _save_relation(
                tx,
                from_node_id,
                node_id,
                from_relation_type,
                from_evidence,
            )
            second_id, second_created = _save_relation(
                tx,
                node_id,
                to_node_id,
                to_relation_type,
                to_evidence,
            )
            removed = tx.run(
                f"MATCH (a:Memory {{node_id: $from_id}})-[r:{old_relation_type}]->"
                "(b:Memory {node_id: $to_id}) WHERE r.link_id = $link_id "
                "DELETE r RETURN count(*) AS removed",
                from_id=from_node_id,
                to_id=to_node_id,
                link_id=old_link_id,
            ).single()
            if not removed or removed["removed"] != 1:
                raise StoreError("invalid_relation: the selected link changed.")
            fact_ids = {fact.fact_key: node_id}
            tx.run(
                "CREATE (e:CaptureEvent {harness: $harness, event_id: $event_id, "
                "fact_key: $fact_key, fact_node_id: $node_id, status: 'saved', "
                "created_on: $created})",
                harness=source.harness,
                event_id=event_id,
                fact_key=fact.fact_key,
                node_id=node_id,
                created=_now(),
            ).consume()
            tx.run(
                "MATCH (s:MemoryState {id: 'memory'}) SET s.active_generation = $generation",
                generation=profile["generation"],
            ).consume()
            return {
                "status": "saved",
                "fact_ids": fact_ids,
                "created": int(created),
                "reused": int(not created),
                "removed_link_id": old_link_id,
                "link_ids": [first_id, second_id],
                "created_links": int(first_created) + int(second_created),
            }

        with self._session() as session:
            return session.execute_write(insert)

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
                link_types=sorted(LINK_TYPES),
            )
            return _node_results(rows, generation)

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
        nodes = {node["node_id"]: node for node in seeds}
        roles = {node_id: {"seed"} for node_id in nodes}
        with self._session() as session:
            for direction, role in (("outgoing", "outgoing"), ("incoming", "incoming")):
                frontier = set(nodes)
                seen = set(frontier)
                depth = 0
                while frontier and (graph_depth is None or depth < graph_depth):
                    pattern = (
                        "(n)-[r]->(other)"
                        if direction == "outgoing"
                        else "(other)-[r]->(n)"
                    )
                    rows = session.run(
                        "MATCH (n:Memory) WHERE n.node_id IN $ids "
                        f"MATCH {pattern} WHERE type(r) IN $link_types "
                        "AND other.status IN ['active', 'superseded'] "
                        "RETURN DISTINCT other.node_id AS node_id",
                        ids=sorted(frontier),
                        link_types=sorted(LINK_TYPES),
                    )
                    next_frontier = {row["node_id"] for row in rows} - seen
                    for node_id in next_frontier:
                        roles.setdefault(node_id, set()).add(role)
                    seen.update(next_frontier)
                    frontier = next_frontier
                    depth += 1
            loaded = _node_results(
                session.run(
                    "MATCH (node:Memory) WHERE node.node_id IN $ids AND node.status IN ['active', 'superseded'] "
                    "WITH node, 0.0 AS score " + _CONTEXT_QUERY,
                    ids=sorted(roles),
                    link_types=sorted(LINK_TYPES),
                ),
                generation,
            )
            records = {node["node_id"]: node for node in loaded}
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
                            if link["relation_with"] in records
                        ],
                    }
                )
            return result

    def remove_links(
        self,
        relation_type: str,
        node_ids: list[str] | None = None,
        endpoint: str | None = None,
        anchors: list[str] | None = None,
    ) -> dict:
        check_text(relation_type, required=True, limit=30)
        if relation_type not in LINK_TYPES:
            raise StoreError(
                "invalid_relation: select a known fact-link type to remove."
            )
        if endpoint is not None and endpoint not in ("incoming", "outgoing"):
            raise StoreError("invalid_input: endpoint must be incoming or outgoing.")

        if node_ids is not None:
            if not isinstance(node_ids, list) or len(node_ids) < 2:
                raise StoreError(
                    "invalid_input: supply at least two distinct node IDs or omit the node list."
                )
            for node_id in node_ids:
                check_text(node_id, required=True)
            if len(set(node_ids)) != len(node_ids):
                raise StoreError("invalid_input: node IDs must be distinct.")

        anchor_ids = None
        if anchors is not None:
            if not isinstance(anchors, list) or not anchors:
                raise StoreError(
                    "invalid_input: supply at least one anchor node ID or omit the anchor list."
                )
            for anchor in anchors:
                check_text(anchor, required=True)
            if len(set(anchors)) != len(anchors):
                raise StoreError("invalid_input: anchor node IDs must be distinct.")
            anchor_ids = list(anchors)
        elif endpoint is not None:
            raise StoreError(
                "invalid_input: an endpoint selection needs an anchor node ID; "
                "remove_links without an anchor would match every link of that type."
            )

        def remove(tx):
            _lock(tx)
            if endpoint is None:
                row = tx.run(
                    f"MATCH (a:Memory)-[r:{relation_type}]->(b:Memory) "
                    "WHERE $node_ids IS NULL OR (a.node_id IN $node_ids AND b.node_id IN $node_ids) "
                    "DELETE r RETURN count(*) AS removed",
                    node_ids=node_ids,
                ).single()
            elif endpoint == "outgoing":
                # Remove links that leave an anchor. The far end is not
                # constrained, which is what allows one end to be edited
                # without also deleting the anchor's other links.
                row = tx.run(
                    f"MATCH (a:Memory)-[r:{relation_type}]->(b:Memory) "
                    "WHERE a.node_id IN $anchor_ids "
                    "AND ($node_ids IS NULL OR b.node_id IN $node_ids) "
                    "DELETE r RETURN count(*) AS removed",
                    anchor_ids=anchor_ids,
                    node_ids=node_ids,
                ).single()
            else:
                row = tx.run(
                    f"MATCH (a:Memory)-[r:{relation_type}]->(b:Memory) "
                    "WHERE b.node_id IN $anchor_ids "
                    "AND ($node_ids IS NULL OR a.node_id IN $node_ids) "
                    "DELETE r RETURN count(*) AS removed",
                    anchor_ids=anchor_ids,
                    node_ids=node_ids,
                ).single()
            return {"status": "removed", "removed": row["removed"]}

        with self._session() as session:
            return session.execute_write(remove)

    def graph_health(self, profile_id: str | None = None) -> dict:
        """Report the structural invariants SKILL.md requires.

        Answers, in one read-only call, what previously needed hand-built
        graph traversal: whether every fact has a directed path from the
        profile, which facts are isolated, how many components exist, and
        whether the profile itself is attached to the graph at all.
        """

        def read(tx):
            # No _lock here: _lock issues a MERGE, which a read transaction
            # rejects. This operation only counts and traverses, so it needs no
            # revision bump.
            nodes = [
                dict(row["node"])
                for row in tx.run(
                    "MATCH (n:Memory) WHERE n.status <> 'deleted' "
                    "RETURN properties(n) AS node"
                )
            ]
            links = [
                dict(row["link"])
                for row in tx.run(
                    "MATCH (a:Memory)-[r]->(b:Memory) "
                    "WHERE a.status <> 'deleted' AND b.status <> 'deleted' "
                    "AND type(r) IN $link_types "
                    "RETURN {from_node: a.node_id, to_node: b.node_id, "
                    "type: type(r)} AS link",
                    link_types=sorted(LINK_TYPES),
                )
            ]
            return nodes, links

        with self._session() as session:
            nodes, links = session.execute_read(read)

        live = {n["node_id"] for n in nodes}
        edges = [
            (l["from_node"], l["to_node"])
            for l in links
            if l["from_node"] in live and l["to_node"] in live
        ]

        # Directed and undirected adjacency, built once and reused. Cycles are
        # tracked with visited sets rather than recursion so a long chain cannot
        # exhaust the interpreter stack.
        outgoing: dict[str, set] = {n: set() for n in live}
        undirected: dict[str, set] = {n: set() for n in live}
        in_degree = {n: 0 for n in live}
        for src, dst in edges:
            outgoing[src].add(dst)
            undirected[src].add(dst)
            undirected[dst].add(src)
            in_degree[dst] += 1

        def reachable(start, adjacency):
            seen = {start}
            stack = [start]
            while stack:
                for nxt in adjacency[stack.pop()]:
                    if nxt not in seen:
                        seen.add(nxt)
                        stack.append(nxt)
            return seen

        # Undirected components, counted without recursion.
        components: list[list[str]] = []
        unseen = set(live)
        while unseen:
            seed = unseen.pop()
            group = {seed}
            stack = [seed]
            while stack:
                for nxt in undirected[stack.pop()]:
                    if nxt in unseen:
                        unseen.discard(nxt)
                        group.add(nxt)
                        stack.append(nxt)
            components.append(sorted(group))
        components.sort(key=len, reverse=True)

        isolated = sorted(n for n in live if not undirected[n])
        no_parent = sorted(n for n in live if in_degree[n] == 0)

        profile = profile_id if profile_id in live else None
        profile_out = profile is not None and len(outgoing[profile]) > 0
        profile_in = profile is not None and in_degree[profile] > 0

        if profile is None:
            directed_from_profile: set[str] = set()
        else:
            directed_from_profile = reachable(profile, outgoing) - {profile}

        undirected_from_profile = (
            reachable(profile, undirected) - {profile} if profile else set()
        )

        # A fact is attached only when the profile can reach it along links.
        unreachable = sorted(live - {profile} - directed_from_profile) if profile else []

        node_count = len(live)
        min_edges = max(node_count - 1, 0)
        return {
            "status": "ok",
            "nodes": node_count,
            "links": len(edges),
            "min_links_for_connectivity": min_edges,
            "density_ratio": round(len(edges) / node_count, 2) if node_count else 0,
            "components": len(components),
            "largest_component": len(components[0]) if components else 0,
            "isolated_nodes": isolated,
            "nodes_without_parent": no_parent,
            "profile_id": profile,
            "profile_found": profile is not None,
            "profile_out_degree": len(outgoing[profile]) if profile else 0,
            "profile_has_outgoing": profile_out,
            "profile_has_incoming": profile_in,
            "profile_isolated": bool(
                profile and not profile_out and not profile_in
            ),
            "reachable_from_profile": len(directed_from_profile),
            "reachable_undirected": len(undirected_from_profile),
            "unreachable_from_profile": unreachable,
            "violations": {
                "profile_missing": profile is None,
                "profile_isolated": bool(
                    profile and not profile_out and not profile_in
                ),
                "isolated_nodes": len(isolated),
                "disconnected_components": len(components) > 1,
                "unreachable_facts": len(unreachable),
            },
        }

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
                "MATCH (s:SourceRef {memory_node_id: $id}) DELETE s",
                id=node_id,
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
                "AND type(r) IN $link_types "
                "RETURN {from_node: a.node_id, to_node: b.node_id, type: type(r), data: properties(r)} AS item",
                "sources": "MATCH (s:SourceRef) MATCH (n:Memory {node_id: s.memory_node_id}) WHERE n.status <> 'deleted' "
                "RETURN {node_id: n.node_id, source: properties(s)} AS item",
                "markers": "MATCH (e:CaptureEvent) RETURN properties(e) AS item",
                "link_markers": "MATCH (e:LinkEvent) RETURN properties(e) AS item",
                "generations": "MATCH (g:EmbeddingGeneration) RETURN properties(g) AS item",
                "state": "MATCH (s:MemoryState) RETURN properties(s) AS item",
            }
            for key, query in queries.items():
                result[key] = [
                    dict(row["item"])
                    for row in tx.run(query, link_types=sorted(LINK_TYPES))
                ]
            return result

        with self._session() as session:
            result = session.execute_read(read)
        for node in result["nodes"]:
            node.setdefault("fact_date", "")
        write_json(Path(destination), result, overwrite=overwrite)
        return len(result["nodes"])
