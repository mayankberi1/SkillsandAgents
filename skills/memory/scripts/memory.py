# /// script
# requires-python = ">=3.12"
# dependencies = ["neo4j==5.27.0", "keyring==25.6.0"]
# ///
"""Portable Memory commands. Run through uv from the installed skill."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import uuid
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

import embedding_client
from memory_common import (
    BOLT_URL,
    CommandParser,
    MemoryError,
    error_result,
    hidden_input,
    host_dirs,
    private_dir,
    read_json,
    read_key,
    write_json,
    write_key,
)
from memory_store import (
    ExistingRelationInput,
    FactInput,
    MemoryStore,
    RelationInput,
    SourceInput,
    check_text,
    validate_capture,
    validate_existing_relations,
    validate_insert_node,
    validate_search_options,
)


def config_dir() -> Path:
    return host_dirs()[0]


def load_config() -> dict:
    path = config_dir() / "config.json"
    return read_json(path) if path.exists() else {}


def save_config(config: dict) -> None:
    private_dir(config_dir())
    write_json(config_dir() / "config.json", config, overwrite=True)


def _driver():
    from neo4j import GraphDatabase

    return GraphDatabase.driver(
        BOLT_URL,
        auth=("neo4j", read_key("neo4j")),
        connection_timeout=10,
        max_transaction_retry_time=10,
    )


def _api_key(profile: dict) -> str | None:
    ref = profile.get("api_key_ref")
    return read_key(ref) if ref else None


def _profile(base_url: str, model: str) -> dict:
    check_text(model, required=True, limit=200)
    embedding_client.check_base_url(base_url)
    return {
        "base_url": base_url,
        "model": model,
        "generation": "gen_" + uuid.uuid4().hex,
        "template_version": embedding_client.TEMPLATE_VERSION,
        "api_key_ref": "",
        "created_on": datetime.now(UTC).isoformat(),
    }


def _embed(texts, profile):
    return embedding_client.embed(
        texts,
        profile["base_url"],
        profile["model"],
        _api_key(profile),
        expected_size=profile.get("size"),
    )


def _payload(args, fields: set[str] | None = None) -> dict:
    text = (
        Path(args.input).read_text(encoding="utf-8")
        if args.input
        else sys.stdin.read(1_000_001)
    )
    if len(text) > 1_000_000:
        raise MemoryError("invalid_input: payload is too large.")
    payload = json.loads(text)
    allowed = (
        fields
        if fields is not None
        else {
            "facts",
            "relations",
            "source",
            "event_id",
            "node_id",
        }
    )
    if not isinstance(payload, dict) or set(payload) - allowed:
        raise MemoryError("invalid_input: unknown payload fields.")
    return payload


def _records(kind, values):
    if not isinstance(values, list) or any(
        not isinstance(item, dict) for item in values
    ):
        raise MemoryError(
            "invalid_input: facts and relations must be lists of objects; source must be an object."
        )
    try:
        return [kind(**item) for item in values]
    except TypeError as exc:
        raise MemoryError(
            "invalid_input: a fact, relation, or source has missing or unknown fields; check the payload format."
        ) from exc


def _capture(payload):
    facts = _records(FactInput, payload.get("facts", []))
    relations = _records(RelationInput, payload.get("relations", []))
    source = _records(SourceInput, [payload.get("source", {})])[0]
    event = payload.get("event_id", "")
    validate_capture(facts, relations, source, event)
    return facts, relations, source, event


def cmd_save_nodes(args) -> dict:
    payload = _payload(args)
    if getattr(args, "correction", False):
        check_text(payload.get("node_id"), required=True)
        if len(_records(FactInput, payload.get("facts", []))) != 1 or payload.get(
            "relations"
        ):
            raise MemoryError(
                "invalid_input: a correction needs one fact and no supplied links."
            )
        payload["relations"] = [
            {
                "from_fact_key": payload["facts"][0]["fact_key"],
                "relation_with": payload["node_id"],
                "relation_type": "UPDATES",
                "evidence": "User correction.",
            }
        ]
    facts, relations, source, event = _capture(payload)
    config = load_config()
    store = MemoryStore(_driver())
    try:
        profile = store.profile(
            config.get("embedding"), pending=config.get("pending_embedding")
        )
        if profile.get("template_version") != embedding_client.TEMPLATE_VERSION:
            raise MemoryError(
                "reembed_required: run reembed before saving fact-text records."
            )
        vectors = _embed(
            [embedding_client.fact_text(asdict(fact)) for fact in facts], profile
        )
        profile["size"] = len(vectors[0])
        store.ensure_schema()
        store.ensure_vector_index(profile["generation"], profile["size"])
        return store.save_nodes(
            facts,
            relations,
            source,
            event,
            dict(zip((f.fact_key for f in facts), vectors, strict=True)),
            profile,
        )
    finally:
        store.close()


def cmd_link_nodes(args) -> dict:
    payload = _payload(args, {"relations", "harness", "event_id"})
    relations = _records(ExistingRelationInput, payload.get("relations", []))
    harness, event_id = payload.get("harness", ""), payload.get("event_id", "")
    validate_existing_relations(relations, harness, event_id)
    store = MemoryStore(_driver())
    try:
        store.ensure_schema()
        return store.link_nodes(relations, harness, event_id)
    finally:
        store.close()


def cmd_insert_node(args) -> dict:
    fields = {
        "fact",
        "from_node_id",
        "to_node_id",
        "old_relation_type",
        "from_relation_type",
        "from_evidence",
        "to_relation_type",
        "to_evidence",
        "source",
        "event_id",
    }
    payload = _payload(args, fields)
    fact = _records(FactInput, [payload.get("fact", {})])[0]
    source = _records(SourceInput, [payload.get("source", {})])[0]
    values = {
        "fact": fact,
        "from_node_id": payload.get("from_node_id", ""),
        "to_node_id": payload.get("to_node_id", ""),
        "old_relation_type": payload.get("old_relation_type", ""),
        "from_relation_type": payload.get("from_relation_type", ""),
        "from_evidence": payload.get("from_evidence", ""),
        "to_relation_type": payload.get("to_relation_type", ""),
        "to_evidence": payload.get("to_evidence", ""),
        "source": source,
        "event_id": payload.get("event_id", ""),
    }
    validate_insert_node(**values)
    config = load_config()
    store = MemoryStore(_driver())
    try:
        profile = store.profile(
            config.get("embedding"), pending=config.get("pending_embedding")
        )
        if profile.get("template_version") != embedding_client.TEMPLATE_VERSION:
            raise MemoryError(
                "reembed_required: run reembed before saving fact-text records."
            )
        vector = _embed([embedding_client.fact_text(asdict(fact))], profile)[0]
        profile["size"] = len(vector)
        store.ensure_schema()
        store.ensure_vector_index(profile["generation"], profile["size"])
        return store.insert_node(
            **values,
            vector=vector,
            profile=profile,
        )
    finally:
        store.close()


def cmd_find(args) -> dict:
    check_text(args.query, required=True)
    validate_search_options(
        getattr(args, "depth", None), getattr(args, "min_score", None)
    )
    if not 1 <= args.limit <= 1000:
        raise MemoryError("invalid_input: limit must be from 1 to 1000.")
    store = MemoryStore(_driver())
    try:
        config = load_config()
        profile = store.profile(
            config.get("embedding"), pending=config.get("pending_embedding")
        )
        vector = _embed([args.query], profile)[0]
        if getattr(args, "command", "find") == "search_context":
            return {
                "results": store.search_context(
                    vector,
                    args.limit,
                    profile["generation"],
                    args.depth,
                    args.min_score,
                )
            }
        return {"results": store.find(vector, args.limit, profile["generation"])}
    finally:
        store.close()


def cmd_store(args) -> dict:
    store = MemoryStore(_driver())
    try:
        if args.command == "remove_links":
            return store.remove_links(
                args.relation_type,
                args.node_ids,
                getattr(args, "endpoint", None),
                getattr(args, "anchors", None),
            )
        if args.command == "graph_health":
            return store.graph_health(getattr(args, "profile_id", None))
        if args.command == "delete":
            store.delete(args.node_id)
            return {"status": "deleted"}
        if args.command == "export":
            return {
                "status": "exported",
                "nodes": store.export(args.destination, overwrite=args.overwrite),
            }
        store.set_source_availability(args.source_ref, args.availability)
        return {"status": "saved"}
    finally:
        store.close()


def cmd_status(args) -> dict:
    config = load_config()
    driver = _driver()
    store = MemoryStore(driver)
    try:
        driver.verify_connectivity()
        profile = store.profile(
            config.get("embedding"), pending=config.get("pending_embedding")
        )
        return {
            "database": "available",
            "embedding_model": profile["model"],
            "embedding_base_url": profile["base_url"],
            "size": profile.get("size"),
            "generation": profile["generation"],
            "pending_rebuild": profile.get("template_version", 1)
            != embedding_client.TEMPLATE_VERSION
            or any(
                config.get("pending_embedding", profile).get(key) != profile.get(key)
                for key in ("base_url", "model", "api_key_ref", "template_version")
            ),
        }
    finally:
        store.close()


def cmd_set_embedding(args) -> dict:
    profile = _profile(args.base_url, args.model)
    config = load_config()
    # Always stage changes. The database owns the active profile after first save.
    config["pending_embedding"] = profile
    if "embedding" not in config:
        config["embedding"] = profile.copy()
    save_config(config)
    return {"status": "saved", "needs_rebuild": True}


def cmd_set_embedding_key(args) -> dict:
    config = load_config()
    profile = config.get("pending_embedding", config.get("embedding"))
    if not profile:
        raise MemoryError("embedding_unconfigured: set the endpoint first.")
    identity = profile["base_url"] + "\n" + profile["model"]
    ref = "embedding-" + hashlib.sha256(identity.encode()).hexdigest()
    write_key(ref, hidden_input("API key (hidden input): "))
    profile["api_key_ref"] = ref
    if config.get("embedding", {}).get("generation") == profile["generation"]:
        config["embedding"]["api_key_ref"] = ref
    save_config(config)
    return {"status": "saved", "needs_rebuild": True}


def cmd_reembed(args) -> dict:
    config = load_config()
    target = config.get("pending_embedding") or config.get("embedding")
    if args.base_url or args.model:
        if not args.base_url or not args.model:
            raise MemoryError("invalid_input: supply both endpoint and model.")
        target = _profile(args.base_url, args.model)
    if not target:
        raise MemoryError("embedding_unconfigured: set the endpoint first.")
    profile = {
        **target,
        "generation": "gen_" + uuid.uuid4().hex,
        "template_version": embedding_client.TEMPLATE_VERSION,
    }
    store = MemoryStore(_driver())
    try:
        store.ensure_schema()
        revision, rows = store.snapshot()
        if not rows:
            raise MemoryError(
                "no_facts: configure the same embedding endpoint/model with set-embedding, then save the first fact."
            )
        vectors = _embed([embedding_client.fact_text(row) for row in rows], profile)
        profile["size"] = len(vectors[0])
        store.ensure_vector_index(profile["generation"], profile["size"])
        store.replace_vectors(revision, rows, vectors, profile)
        # No config switch here: the graph transaction is the sole active-profile owner.
        return {
            "status": "switched",
            "generation": profile["generation"],
            "size": profile["size"],
        }
    finally:
        store.close()


def build_parser() -> argparse.ArgumentParser:
    parser = CommandParser(description="Memory skill commands.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("save_nodes", "correct"):
        p = sub.add_parser(name)
        p.add_argument("--input", help="JSON file; defaults to standard input.")
        p.set_defaults(func=cmd_save_nodes, correction=name == "correct")
    p = sub.add_parser("link_nodes")
    p.add_argument("--input", help="JSON file; defaults to standard input.")
    p.set_defaults(func=cmd_link_nodes)
    p = sub.add_parser("insert_node")
    p.add_argument("--input", help="JSON file; defaults to standard input.")
    p.set_defaults(func=cmd_insert_node)
    p = sub.add_parser("find")
    p.add_argument("--query", required=True)
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(func=cmd_find)
    p = sub.add_parser("search_context")
    p.add_argument("--query", required=True)
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--depth", type=int)
    p.add_argument("--min-score", type=float)
    p.set_defaults(func=cmd_find)
    p = sub.add_parser("graph_health")
    p.add_argument(
        "--profile-id",
        help="Central profile node to measure directed reachability from.",
    )
    p.set_defaults(func=cmd_store)
    p = sub.add_parser("remove_links")
    p.add_argument("--relation-type", required=True)
    p.add_argument(
        "--node-id",
        action="append",
        dest="node_ids",
        help="Repeat for each node; omit to select all nodes.",
    )
    p.add_argument(
        "--endpoint",
        choices=["incoming", "outgoing"],
        help="Select links arriving at, or leaving, an anchor node.",
    )
    p.add_argument(
        "--anchor",
        action="append",
        dest="anchors",
        help="Anchor node for an endpoint selection; repeat for each anchor.",
    )
    p.set_defaults(func=cmd_store)
    p = sub.add_parser("delete")
    p.add_argument("--node-id", required=True)
    p.set_defaults(func=cmd_store)
    p = sub.add_parser("export")
    p.add_argument("--destination", required=True)
    p.add_argument(
        "--overwrite",
        action="store_true",
        help="Use only after explicit overwrite approval.",
    )
    p.set_defaults(func=cmd_store)
    p = sub.add_parser("set-source-status")
    p.add_argument("--source-ref", required=True)
    p.add_argument(
        "--availability", choices=["available", "unavailable"], required=True
    )
    p.set_defaults(func=cmd_store)
    sub.add_parser("status").set_defaults(func=cmd_status)
    cfg = sub.add_parser("config").add_subparsers(dest="config_command", required=True)
    p = cfg.add_parser("set-embedding")
    p.add_argument("--base-url", required=True)
    p.add_argument("--model", required=True)
    p.set_defaults(func=cmd_set_embedding)
    cfg.add_parser("set-embedding-key").set_defaults(func=cmd_set_embedding_key)
    p = sub.add_parser("reembed")
    p.add_argument("--base-url")
    p.add_argument("--model")
    p.set_defaults(func=cmd_reembed)
    return parser


def main(argv: list[str]) -> int:
    operation = "memory"
    try:
        args = build_parser().parse_args(argv)
        operation = getattr(args, "command", "memory")
        print(json.dumps(args.func(args), allow_nan=False))
        return 0
    except Exception as exc:  # noqa: BLE001 - Never expose private exception content.
        result = error_result(
            exc,
            operation,
            safe=isinstance(exc, (MemoryError, embedding_client.EmbeddingError)),
        )
        if operation == "insert_node":
            result["next_step"] += (
                " If the commit result is unknown, retry with the same event ID."
            )
        print(json.dumps(result), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
