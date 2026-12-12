# /// script
# requires-python = ">=3.12"
# dependencies = ["pytest==9.0.2"]
# ///
"""Directional graph search with no database connection."""

import sys
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import memory
import memory_store as graph

GEN = "gen_" + "a" * 32


def test_search_keeps_directions_separate():
    edges = {("b", "a"), ("a", "f"), ("c", "b"), ("d", "c"), ("x", "a")}
    facts = {key: {"node_id": key, "fact": key, "status": "active"} for key in "abcdfx"}
    calls = []
    session = Mock()

    def run(query, **params):
        calls.append((query, params))
        if "RETURN DISTINCT other.node_id" in query:
            ids = set(params["ids"])
            if "MATCH (n)-[r]->(other)" in query:
                selected = {target for source, target in edges if source in ids}
            else:
                selected = {source for source, target in edges if target in ids}
            return [{"node_id": key} for key in selected]
        return [
            {"node": facts[key], "score": 0.0, "sources": [], "relations": []}
            for key in params["ids"]
        ]

    session.run.side_effect = run
    session.__enter__ = Mock(return_value=session)
    session.__exit__ = Mock(return_value=None)
    store = graph.MemoryStore(Mock())
    store._session = Mock(return_value=session)
    store.find = Mock(return_value=[{"node_id": "b", "score": 0.9}])
    result = store.search_context([0.1, 0.2], 10, GEN)
    assert {item["node_id"] for item in result} == {"a", "b", "c", "d", "f"}
    assert "x" not in {item["node_id"] for item in result}
    assert {item["node_id"]: item["context_roles"] for item in result}["b"] == ["seed"]
    assert {item["node_id"]: item["context_roles"] for item in result}["d"] == [
        "incoming"
    ]
    assert all(
        params.get("link_types") == sorted(graph.LINK_TYPES)
        for query, params in calls
        if "[r]" in query
    )
    limited = store.search_context([0.1, 0.2], 10, GEN, graph_depth=1)
    assert {item["node_id"] for item in limited} == {"a", "b", "c"}


def test_parent_commands_are_absent():
    parser = memory.build_parser()
    commands = parser._subparsers._group_actions[0].choices
    assert "set_parent" not in commands
    assert "set_parents" not in commands
