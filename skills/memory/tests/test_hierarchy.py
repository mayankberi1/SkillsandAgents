# /// script
# requires-python = ">=3.12"
# dependencies = ["pytest==9.0.2"]
# ///
"""Hierarchy behavior against a small in-memory graph; no network/database."""

import copy
import io
import json
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import memory
import memory_store as graph

GEN = "gen_" + "a" * 32
PROFILE = {"generation": GEN, "size": 2, "model": "test", "template_version": 2}


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def denied(*args, **kwargs):
        raise AssertionError("Tests must not use a live network or database.")

    monkeypatch.setattr(memory.embedding_client.socket, "getaddrinfo", denied)
    monkeypatch.setattr(memory.embedding_client.socket, "create_connection", denied)


class Rows(list):
    def single(self):
        return self[0] if self else None

    def consume(self):
        pass


def node(node_id, parent="", status="active", **extra):
    return {
        "node_id": node_id,
        "parent_node_id": parent,
        "status": status,
        "fact": "Fact " + node_id,
        "what": "Fact " + node_id,
        **extra,
    }


class Session:
    def __init__(self, driver):
        self.driver = driver
        self.nodes = driver.nodes
        self.calls = []
        self.writing = False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute_write(self, callback):
        self.nodes = copy.deepcopy(self.driver.nodes)
        self.writing = True
        result = callback(self)
        self.driver.nodes = self.nodes
        self.driver.writes.extend(self.calls)
        return result

    def run(self, query, **params):
        self.calls.append((query, params))
        self.driver.calls.append((query, params))
        if self.writing and len(self.calls) == self.driver.fail_at:
            raise RuntimeError("injected failure")
        if "AS state" in query:
            return Rows([{"state": {"revision": 1}}])
        if "RETURN n.parent_node_id AS parent_node_id" in query:
            n = self.nodes.get(params["id"])
            return (
                Rows(
                    [
                        {
                            "parent_node_id": n.get("parent_node_id"),
                            "parent_node_ids": n.get("parent_node_ids", []),
                        }
                    ]
                )
                if n and n["status"] != "deleted"
                else Rows()
            )
        if "MERGE (n)-[:HAS_PARENT]->(p)" in query:
            self.nodes[params["id"]].pop("parent_node_id", None)
            self.nodes[params["id"]]["parent_node_ids"] = list(params["parents"])
        if "CREATE (n:Memory)" in query:
            self.nodes[params["values"]["node_id"]] = dict(params["values"])
        if "n.dedup_key IS NULL" in query:
            return Rows(
                [
                    {"node": n}
                    for n in self.nodes.values()
                    if n["status"] == "active"
                    and not n.get("dedup_key", "").startswith("v2:")
                ]
            )
        if "RETURN n.node_id AS node_id" in query and "key" in params:
            return Rows(
                [
                    {"node_id": n["node_id"]}
                    for n in self.nodes.values()
                    if n.get("dedup_key") == params["key"] and n["status"] == "active"
                ]
            )
        if "SET n.dedup_key" in query:
            self.nodes[params["id"]]["dedup_key"] = params["key"]
        if "RETURN n.node_id AS node_id, n.parent_node_id" in query:
            # A lightweight hierarchy read has no vectors or semantic adjacency.
            children = "n.parent_node_id IN $ids" in query
            return Rows(
                [
                    {
                        k: n.get(k)
                        for k in (
                            "node_id",
                            "parent_node_id",
                            "parent_node_ids",
                            "status",
                        )
                    }
                    for n in self.nodes.values()
                    if (
                        bool(
                            set(
                                (n.get("parent_node_ids") or [])
                                + (
                                    [n["parent_node_id"]]
                                    if n.get("parent_node_id")
                                    else []
                                )
                            )
                            & set(params["ids"])
                        )
                        if children
                        else n["node_id"] in params["ids"]
                    )
                    and (
                        n["status"] == "active"
                        if children
                        else n["status"] != "deleted"
                    )
                ]
            )
        if "RETURN properties(node) AS node" in query:
            if "queryNodes" in query:
                selected = [
                    (key, score)
                    for key, score in self.driver.seeds[: params["limit"]]
                    if key in self.nodes and self.nodes[key]["status"] == "active"
                ]
            else:
                selected = [
                    (key, 0.0)
                    for key in params["ids"]
                    if key in self.nodes and self.nodes[key]["status"] != "deleted"
                ]
            rows = Rows()
            for key, score in selected:
                relations = []
                for source, target, kind in self.driver.links:
                    if key not in (source, target):
                        continue
                    other = target if source == key else source
                    if other in self.nodes and self.nodes[other]["status"] != "deleted":
                        relations.append(
                            {
                                "relation_with": other,
                                "relation_type": kind,
                                "from_node_id": source,
                                "to_node_id": target,
                                "evidence": "Supported",
                            }
                        )
                rows.append(
                    {
                        "node": self.nodes[key],
                        "score": score,
                        "sources": [{"source_ref": "source-" + key}],
                        "relations": relations,
                    }
                )
            return rows
        return Rows()


class Driver:
    def __init__(self, nodes, seeds=(), links=(), fail_at=None):
        self.nodes = {n["node_id"]: n for n in nodes}
        self.seeds = seeds
        self.links = links
        self.calls = []
        self.writes = []
        self.fail_at = fail_at

    def session(self):
        return Session(self)


def example(seeds=(("project_a", 0.9),), links=()):
    return Driver(
        [
            node("root", fact="An ordinary root with no profile label"),
            node("work", "root"),
            node("project_a", "work"),
            node("task", "project_a"),
            node("detail", "task"),
            node("project_b", "work"),
            node("b_task", "project_b"),
            node("health", "root"),
            node("exercise", "health"),
            node("neighbor"),
            node("neighbor_child", "neighbor"),
        ],
        seeds,
        links,
    )


def search(driver, depth=None, min_score=None):
    return graph.MemoryStore(driver).search_context([1, 0], 10, GEN, depth, min_score)


def ids(result):
    return {n["node_id"] for n in result}


def test_upward_never_turns_down_at_ancestors():
    result = search(example())
    assert ids(result) == {"project_a", "task", "detail", "work", "root"}
    assert len(result) == len(ids(result))
    assert all("vector" not in key for n in result for key in n)
    assert all(n["sources"] for n in result)


def test_no_special_profile_or_centre_rule():
    driver = example(seeds=(("root", 0.9),))
    driver.nodes["root"]["fact"] = "User profile: one identity fact"
    assert ids(search(driver)) == set(driver.nodes) - {"neighbor", "neighbor_child"}


@pytest.mark.parametrize(
    "depth,expected",
    [
        (0, {"project_a"}),
        (1, {"project_a", "task", "work"}),
        (2, {"project_a", "task", "detail", "work", "root"}),
    ],
)
def test_optional_depth_limits_both_directions(depth, expected):
    assert ids(search(example(), depth)) == expected


def test_semantic_links_add_only_endpoint_not_neighbor_tree_or_links():
    links = [
        ("neighbor", "project_a", "SUPPORTS"),
        ("neighbor", "health", "SUPPORTS"),
        ("work", "project_b", "CONTRADICTS"),
        ("project_a", "exercise", "RELATED_TO"),
    ]
    result = search(example(links=links))
    assert ids(result) == {"project_a", "task", "detail", "work", "root", "neighbor"}
    neighbor = next(n for n in result if n["node_id"] == "neighbor")
    assert neighbor["context_roles"] == ["linked"]
    assert all(
        link["relation_with"] in ids(result) for n in result for link in n["relations"]
    )


def test_depth_includes_semantic_hop_from_descendants():
    driver = example(links=[("task", "neighbor", "EXTENDS")])
    assert "neighbor" not in ids(search(driver, 1))
    assert "neighbor" in ids(search(driver, 2))


def test_min_score_filters_seeds_only_and_keeps_all_reached_nodes():
    driver = example(seeds=(("project_a", 0.9), ("health", 0.7), ("task", 0.6)))
    result = search(driver, min_score=0.8)
    assert ids(result) == {"project_a", "task", "detail", "work", "root"}
    assert next(n for n in result if n["node_id"] == "task")["score"] is None
    assert sum("queryNodes" in q for q, _ in driver.calls) == 1


def test_duplicate_seed_and_paths_return_one_node_with_highest_seed_score():
    result = search(
        example(seeds=(("project_a", 0.9), ("project_a", 0.8), ("task", 0.85)))
    )
    assert len(result) == len(ids(result)) == 5
    assert next(n for n in result if n["node_id"] == "project_a")["score"] == 0.9


def test_no_threshold_is_applied_when_omitted():
    assert "health" in ids(search(example(seeds=(("health", 0.01),))))
    assert search(example(), min_score=1) == []


@pytest.mark.parametrize(
    "depth,score",
    [
        (-1, None),
        (True, None),
        (1.5, None),
        (None, -0.1),
        (None, 1.1),
        (None, float("nan")),
        (None, float("inf")),
        (None, True),
    ],
)
def test_invalid_search_options_fail_before_database(depth, score):
    driver = example()
    with pytest.raises(graph.StoreError):
        search(driver, depth, score)
    assert not driver.calls


def test_legacy_hierarchy_cycles_terminate_and_deduplicate():
    driver = Driver([node("a", "b"), node("b", "a")], [("a", 0.9)])
    result = search(driver)
    assert ids(result) == {"a", "b"}
    assert len(result) == 2
    assert len(driver.calls) < 10


def test_deleted_content_excluded_and_superseded_ancestor_retained_as_history():
    driver = example(links=[("project_a", "neighbor", "UPDATES")])
    driver.nodes["work"]["status"] = "superseded"
    driver.nodes["detail"]["status"] = "deleted"
    driver.nodes["neighbor"]["status"] = "deleted"
    result = search(driver)
    assert ids(result) == {"project_a", "task", "work", "root"}
    assert next(n for n in result if n["node_id"] == "work")["status"] == "superseded"


def test_unparented_legacy_node_does_not_infer_hierarchy_from_semantics():
    result = search(
        Driver(
            [node("a"), node("b"), node("c", "b")], [("a", 1)], [("a", "b", "EXTENDS")]
        )
    )
    assert ids(result) == {"a", "b"}


@pytest.mark.parametrize(
    "child,parent",
    [("work", "project_a"), ("missing", "root"), ("task", "missing"), ("task", "task")],
)
def test_set_parent_rejects_cycles_missing_and_self_without_writes(child, parent):
    driver = example()
    before = copy.deepcopy(driver.nodes)
    with pytest.raises(graph.StoreError):
        graph.MemoryStore(driver).set_parent(child, parent)
    assert driver.nodes == before
    assert not driver.writes


def test_set_parent_moves_only_one_parent_reference():
    driver = example()
    result = graph.MemoryStore(driver).set_parent("project_a", "health")
    assert result["parent_node_id"] == "health"
    assert driver.nodes["project_a"]["parent_node_ids"] == ["health"]
    assert driver.nodes["task"]["parent_node_id"] == "project_a"


def save(driver, facts):
    return graph.MemoryStore(driver).save_nodes(
        facts,
        [],
        graph.SourceInput("test", "c"),
        "event",
        {f.fact_key: [1, 0] for f in facts},
        PROFILE,
    )


@pytest.mark.parametrize("reverse", [False, True])
def test_same_batch_parent_and_child_save_together(reverse):
    driver = Driver([])
    facts = [
        graph.FactInput("parent", "One parent fact"),
        graph.FactInput("child", "One child fact", parent_fact_key="parent"),
    ]
    result = save(driver, facts[::-1] if reverse else facts)
    child = driver.nodes[result["fact_ids"]["child"]]
    assert child["parent_node_ids"] == [result["fact_ids"]["parent"]]
    assert "parent_fact_key" not in child
    assert any("CaptureEvent" in q and "CREATE" in q for q, _ in driver.writes)


@pytest.mark.parametrize(
    "facts",
    [
        [graph.FactInput("a", "One fact", parent_fact_key="missing")],
        [graph.FactInput("a", "One fact", parent_fact_key="a")],
        [
            graph.FactInput("a", "One fact", parent_fact_key="b"),
            graph.FactInput("b", "Another fact", parent_fact_key="a"),
        ],
        [graph.FactInput("a", "One fact", parent_node_id="x", parent_fact_key="a")],
    ],
)
def test_bad_batch_parents_validate_before_writes(facts):
    driver = Driver([])
    with pytest.raises(graph.StoreError):
        save(driver, facts)
    assert not driver.calls


def test_resolved_duplicate_self_parent_rolls_back():
    driver = Driver([])
    with pytest.raises(graph.StoreError, match="cycle"):
        save(
            driver,
            [
                graph.FactInput("a", "Same fact"),
                graph.FactInput("b", "Same fact", parent_fact_key="a"),
            ],
        )
    assert driver.nodes == {} and not driver.writes


def test_reused_fact_adds_parent_without_losing_existing_parents():
    driver = example()
    save(driver, [graph.FactInput("a", "Fact project_a", parent_node_ids=["health"])])
    assert set(driver.nodes["project_a"]["parent_node_ids"]) == {"work", "health"}


def test_every_parent_capture_failure_rolls_back():
    facts = [graph.FactInput("a", "One fact", parent_node_id="root")]
    successful = Driver([node("root")])
    save(successful, facts)
    for step in range(1, len(successful.writes) + 1):
        driver = Driver([node("root")], fail_at=step)
        with pytest.raises(RuntimeError):
            save(driver, facts)
        assert set(driver.nodes) == {"root"} and not driver.writes


def test_cli_search_options_and_single_embedding_call(monkeypatch, capsys):
    store = Mock()
    store.profile.return_value = PROFILE
    store.search_context.return_value = [{"node_id": "a"}]
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    monkeypatch.setattr(memory, "load_config", dict)
    embed = Mock(return_value=[[1, 0]])
    monkeypatch.setattr(memory, "_embed", embed)
    assert (
        memory.main(
            [
                "search_context",
                "--query",
                "one fact",
                "--depth",
                "2",
                "--min-score",
                "0.8",
            ]
        )
        == 0
    )
    store.search_context.assert_called_once_with([1, 0], 10, GEN, 2, 0.8)
    assert embed.call_count == 1
    assert json.loads(capsys.readouterr().out)["results"] == [{"node_id": "a"}]
    store.close.assert_called_once()


@pytest.mark.parametrize(
    "option,value", [("--depth", "-1"), ("--min-score", "nan"), ("--min-score", "2")]
)
def test_bad_cli_search_options_do_not_embed(monkeypatch, option, value, capsys):
    driver = Mock()
    monkeypatch.setattr(memory, "_driver", driver)
    assert memory.main(["search_context", "--query", "one fact", option, value]) == 1
    assert json.loads(capsys.readouterr().err)["code"] == "invalid_input"
    driver.assert_not_called()


def test_cli_parent_uses_supported_command_and_no_embedding(monkeypatch, capsys):
    store = Mock()
    store.set_parent.return_value = {"status": "saved"}
    monkeypatch.setattr(
        memory.sys, "stdin", io.StringIO('{"node_id":"a","parent_node_id":"b"}')
    )
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    assert memory.main(["set_parent"]) == 0
    store.set_parent.assert_called_once_with("a", "b")
    assert json.loads(capsys.readouterr().out)["status"] == "saved"
    store.close.assert_called_once()


@pytest.mark.parametrize("deleted", ["project_a", "root"])
def test_parent_assignment_rejects_deleted_chain_or_child(deleted):
    driver = example()
    driver.nodes[deleted]["status"] = "deleted"
    with pytest.raises(graph.StoreError):
        graph.MemoryStore(driver).set_parent("project_a", "work")
    assert not driver.writes


def test_distinct_node_ids_are_not_merged_by_text():
    driver = Driver(
        [
            node("a", fact="Same wording", who="A"),
            node("b", fact="Same wording", who="B"),
        ],
        [("a", 0.9), ("b", 0.8)],
    )
    assert ids(search(driver)) == {"a", "b"}


def test_parent_index_is_installed_by_existing_schema_command():
    driver = Driver([])
    graph.MemoryStore(driver).ensure_schema()
    assert any(
        "CREATE INDEX" in query and "n.parent_node_id" in query
        for query, _ in driver.calls
    )


def test_multiple_parents_and_children_are_traversed_without_duplicate_nodes():
    driver = Driver(
        [
            node("root"),
            node("left", parent_node_ids=["root"]),
            node("right", parent_node_ids=["root"]),
            node("shared", parent_node_ids=["left", "right"]),
            node("child_a", parent_node_ids=["shared"]),
            node("child_b", parent_node_ids=["shared"]),
            node("unrelated", parent_node_ids=["left"]),
        ],
        [("shared", 0.9)],
    )
    result = search(driver)
    assert ids(result) == {"root", "left", "right", "shared", "child_a", "child_b"}
    assert len(result) == len(ids(result))
    shared = next(n for n in result if n["node_id"] == "shared")
    assert set(shared["parent_node_ids"]) == {"left", "right"}
    assert "parent_node_id" not in shared


def test_capture_can_mix_saved_and_new_parents_in_same_transaction():
    driver = Driver([node("saved")])
    result = save(
        driver,
        [
            graph.FactInput("a", "A parent fact"),
            graph.FactInput(
                "b",
                "One shared detail",
                parent_node_ids=["saved"],
                parent_fact_keys=["a"],
            ),
        ],
    )
    child = driver.nodes[result["fact_ids"]["b"]]
    assert set(child["parent_node_ids"]) == {"saved", result["fact_ids"]["a"]}
    assert "parent_fact_keys" not in child


def test_shared_ancestors_are_not_mistaken_for_cycles():
    driver = Driver(
        [
            node("root"),
            node("a", parent_node_ids=["root"]),
            node("b", parent_node_ids=["root"]),
            node("child"),
        ]
    )
    result = graph.MemoryStore(driver).set_parents("child", ["a", "b", "a"])
    assert result["parent_node_ids"] == ["a", "b"]
    assert driver.nodes["child"]["parent_node_ids"] == ["a", "b"]
    graph.MemoryStore(driver).set_parents("child", [])
    assert driver.nodes["child"]["parent_node_ids"] == []


def test_cycle_in_any_parent_path_rejects_whole_assignment():
    driver = Driver(
        [node("root"), node("a", parent_node_ids=["root", "child"]), node("child")]
    )
    with pytest.raises(graph.StoreError, match="cycle"):
        graph.MemoryStore(driver).set_parents("child", ["root", "a"])
    assert not driver.writes


@pytest.mark.parametrize("parent_ids", [None, "root", [None], [""], [[]]])
def test_bad_parent_lists_rejected_without_transaction(parent_ids):
    driver = Driver([node("root"), node("child")])
    with pytest.raises(graph.StoreError):
        graph.MemoryStore(driver).set_parents("child", parent_ids)
    assert not driver.calls


def test_new_records_store_fact_text_without_dedicated_question_fields():
    driver = Driver([])
    result = save(
        driver,
        [graph.FactInput("a", "Mayank lives in Murrumbeena, Victoria, Australia.")],
    )
    stored = driver.nodes[result["fact_ids"]["a"]]
    assert not {"what", "why", "who", "when", "how"} & set(stored)
    assert stored["fact"] == "Mayank lives in Murrumbeena, Victoria, Australia."


def test_legacy_input_qualifiers_are_folded_into_fact_instead_of_lost():
    driver = Driver([])
    result = save(
        driver, [graph.FactInput("a", "Age is 45", who="Mayank", when="2026-12-12")]
    )
    stored = driver.nodes[result["fact_ids"]["a"]]
    assert stored["fact"] == "Age is 45\nwho: Mayank\nwhen: 2026-12-12"
    assert not {"what", "why", "who", "when", "how"} & set(stored)


def test_normal_reads_show_only_vector_alias_and_preserve_old_qualifiers():
    driver = Driver(
        [
            node(
                "old",
                who="Mayank",
                when="2026",
                **{
                    graph.vector_property(GEN): [1, 0],
                    "vector_gen_" + "b" * 32: [0, 1],
                },
            )
        ],
        [("old", 0.9)],
    )
    result = graph.MemoryStore(driver).find([1, 0], 10, GEN)[0]
    assert result["vector"] == [1, 0]
    assert not any(k.startswith("vector_") for k in result)
    assert not {"what", "why", "who", "when", "how"} & set(result)
    assert "who: Mayank" in result["fact"]
    assert "when: 2026" in result["fact"]


def test_old_fingerprint_is_reused_with_preserved_fact_qualifiers():
    legacy = node(
        "old", fact="Age is 45", what="Age is 45", who="Mayank", dedup_key="v1:old"
    )
    driver = Driver([legacy])
    result = save(driver, [graph.FactInput("a", "Age is 45\nwho: Mayank")])
    assert result["fact_ids"] == {"a": "old"}
    assert result["created"] == 0
    assert driver.nodes["old"]["dedup_key"].startswith("v2:")


def test_set_parents_cli_forwards_full_list(monkeypatch, capsys):
    store = Mock()
    store.set_parents.return_value = {"status": "saved", "parent_node_ids": ["a", "b"]}
    monkeypatch.setattr(
        memory.sys,
        "stdin",
        io.StringIO('{"node_id":"child","parent_node_ids":["a","b"]}'),
    )
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    assert memory.main(["set_parents"]) == 0
    store.set_parents.assert_called_once_with("child", ["a", "b"])
    assert json.loads(capsys.readouterr().out)["parent_node_ids"] == ["a", "b"]


def test_old_embedding_template_blocks_capture_before_embedding(monkeypatch, capsys):
    store = Mock()
    store.profile.return_value = {**PROFILE, "template_version": 1}
    monkeypatch.setattr(
        memory.sys,
        "stdin",
        io.StringIO(
            json.dumps(
                {
                    "facts": [{"fact_key": "a", "fact": "One fact"}],
                    "source": {"harness": "test", "conversation_id": "c"},
                    "event_id": "e",
                }
            )
        ),
    )
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    monkeypatch.setattr(memory, "load_config", dict)
    embed = Mock()
    monkeypatch.setattr(memory, "_embed", embed)
    assert memory.main(["save_nodes"]) == 1
    assert json.loads(capsys.readouterr().err)["code"] == "reembed_required"
    embed.assert_not_called()
    store.save_nodes.assert_not_called()


def test_downward_does_not_turn_up_through_a_shared_child():
    driver = Driver(
        [
            node("root"),
            node("a", parent_node_ids=["root"]),
            node("b", parent_node_ids=["root"]),
            node("shared", parent_node_ids=["a", "b"]),
        ],
        [("a", 0.9)],
    )
    assert ids(search(driver)) == {"a", "root", "shared"}


def test_all_plural_parent_write_failures_roll_back():
    facts = [graph.FactInput("detail", "One shared fact", parent_node_ids=["a", "b"])]
    original = [
        node("root"),
        node("a", parent_node_ids=["root"]),
        node("b", parent_node_ids=["root"]),
    ]
    successful = Driver(copy.deepcopy(original))
    save(successful, facts)
    for step in range(1, len(successful.writes) + 1):
        driver = Driver(copy.deepcopy(original), fail_at=step)
        with pytest.raises(RuntimeError):
            save(driver, facts)
        assert set(driver.nodes) == {"root", "a", "b"}
        assert not driver.writes


def test_semantic_writer_cannot_bypass_parent_cycle_validation():
    with pytest.raises(graph.StoreError):
        graph.validate_existing_relations(
            [graph.ExistingRelationInput("a", "b", "HAS_PARENT")], "test", "e"
        )
