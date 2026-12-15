# /// script
# requires-python = ">=3.12"
# dependencies = ["pytest==9.0.2", "neo4j==5.27.0"]
# ///
"""Isolated regression checks. No installed skill, live graph, or network needed."""

import copy
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import embedding_client as embedding
import memory
import memory_common as common
import memory_store as graph
import neo4j_setup as setup
import setup_runtime as worker

GEN = "gen_" + "a" * 32
PROFILE = {
    "generation": GEN,
    "base_url": "https://api.example/v1",
    "model": "test",
    "size": 2,
    "template_version": 2,
    "api_key_ref": "",
}
SOURCE = graph.SourceInput("test", "chat")
FACT = graph.FactInput("f1", "The project uses a graph.")


@pytest.mark.parametrize(
    "fact_date",
    [
        "",
        "2024-02-29",
        "2024-02-29T12:30:00",
        "2024-02-29T12:30:00+11:00",
        "2024-02-29T01:30:00Z",
    ],
)
def test_valid_fact_dates(fact_date):
    graph.validate_fact(graph.FactInput("f1", "A dated fact.", fact_date=fact_date))


@pytest.mark.parametrize("fact_date", [None, "tomorrow", "2023-02-29", "2024-13-01"])
def test_invalid_fact_dates_fail_validation(fact_date):
    with pytest.raises(common.MemoryError, match="invalid_input"):
        graph.validate_fact(graph.FactInput("f1", "A dated fact.", fact_date=fact_date))


def test_parser_registers_insert_command():
    commands = memory.build_parser()._subparsers._group_actions[0].choices
    assert commands["insert_node"].get_default("func") == memory.cmd_insert_node
    assert "backfill_fact_dates" not in commands


def test_insert_command_rejects_bad_link_type_before_embedding(monkeypatch):
    payload = {
        "fact": {
            "fact_key": "inserted",
            "fact": "The project opened on 2024-05-03.",
            "fact_date": "2024-05-03",
        },
        "from_node_id": "earlier",
        "to_node_id": "later",
        "old_relation_type": "UPDATES",
        "from_relation_type": "RELATED_TO",
        "to_relation_type": "EXTENDS",
        "source": graph.asdict(SOURCE),
        "event_id": "insert-event",
    }
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO(json.dumps(payload)))
    embed = Mock()
    monkeypatch.setattr(memory, "_embed", embed)
    with pytest.raises(common.MemoryError, match="unknown fact-link type"):
        memory.cmd_insert_node(SimpleNamespace(input=None))
    embed.assert_not_called()


def test_insert_command_passes_validated_fact_and_vector(monkeypatch):
    payload = {
        "fact": {
            "fact_key": "inserted",
            "fact": "The project opened on 2024-05-03.",
            "fact_date": "2024-05-03",
        },
        "from_node_id": "earlier",
        "to_node_id": "later",
        "old_relation_type": "UPDATES",
        "from_relation_type": "EXTENDS",
        "from_evidence": "First link evidence.",
        "to_relation_type": "UPDATES",
        "to_evidence": "Second link evidence.",
        "source": graph.asdict(SOURCE),
        "event_id": "insert-event",
    }
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO(json.dumps(payload)))
    monkeypatch.setattr(memory, "load_config", dict)
    monkeypatch.setattr(memory, "_driver", lambda: object())
    monkeypatch.setattr(memory, "_embed", lambda texts, profile: [[1, 0]])
    store = Mock()
    store.profile.return_value = PROFILE.copy()
    store.insert_node.return_value = {"status": "saved"}
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    assert memory.cmd_insert_node(SimpleNamespace(input=None)) == {"status": "saved"}
    call = store.insert_node.call_args.kwargs
    assert call["fact"].fact_date == "2024-05-03"
    assert call["vector"] == [1, 0]
    store.close.assert_called_once()


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def denied(*args, **kwargs):
        raise AssertionError("Tests must not use a live network or database.")

    monkeypatch.setattr(embedding.socket, "getaddrinfo", denied)
    monkeypatch.setattr(embedding.socket, "create_connection", denied)
    monkeypatch.setattr(setup.urllib.request, "urlopen", denied)


@pytest.mark.parametrize(
    "url,address",
    [
        ("http://127.0.0.1/v1", "127.0.0.1"),
        ("http://192.168.1.2/v1", "192.168.1.2"),
        ("http://[::1]/v1", "::1"),
        ("http://[fd00::1]/v1", "fd00::1"),
        ("https://api.example/v1", "1.1.1.1"),
    ],
)
def test_allowed_endpoints(monkeypatch, url, address):
    monkeypatch.setattr(embedding, "_addresses", lambda *args: [address])
    assert embedding.check_base_url(url).endswith("/embeddings")


@pytest.mark.parametrize(
    "url,address",
    [
        ("http://public.example/v1", "1.1.1.1"),
        ("http://169.254.169.254/v1", "169.254.169.254"),
        ("http://0.0.0.0/v1", "0.0.0.0"),
        ("https://host.local/v1", "1.1.1.1"),
        ("ftp://127.0.0.1/v1", "127.0.0.1"),
        ("https://user:pass@host/v1", "1.1.1.1"),
        ("https://host/v1?q=a", "1.1.1.1"),
        ("https://host/v1#x", "1.1.1.1"),
        ("https://host:bad/v1", "1.1.1.1"),
        ("https://host/\n", "1.1.1.1"),
    ],
)
def test_rejected_endpoints(monkeypatch, url, address):
    monkeypatch.setattr(embedding, "_addresses", lambda *args: [address])
    with pytest.raises(embedding.EmbeddingError):
        embedding.check_base_url(url)


def test_mixed_dns_rejected(monkeypatch):
    monkeypatch.setattr(
        embedding, "_addresses", lambda *args: ["192.168.1.2", "1.1.1.1"]
    )
    with pytest.raises(embedding.EmbeddingError):
        embedding.check_base_url("http://host.local/v1")


@pytest.mark.parametrize(
    "vector", [[], [float("nan")], [float("inf")], [True], ["1"], None]
)
def test_bad_vectors(vector):
    with pytest.raises(embedding.EmbeddingError):
        embedding._check_vector(vector)


def test_fact_template():
    assert embedding.fact_text({"fact": "a"}) == "a"
    assert embedding._check_vector([1, 0.5]) == [1.0, 0.5]


@pytest.mark.parametrize(
    "field,value",
    [
        ("fact", "password: abc"),
        ("confidence", float("nan")),
        ("confidence", True),
        ("confidence", "1"),
        ("fact", ""),
        ("fact_key", "secret: value"),
    ],
)
def test_bad_fact_fields(field, value):
    fact = copy.copy(FACT)
    setattr(fact, field, value)
    with pytest.raises(common.MemoryError):
        graph.validate_fact(fact)


@pytest.mark.parametrize(
    "field,value",
    [
        ("harness", "token: abc"),
        ("conversation_id", ""),
        ("source_uri", "https://x?a=b"),
        ("event_time", "2026-12-11"),
        ("event_time", "token: value"),
    ],
)
def test_bad_sources(field, value):
    source = copy.copy(SOURCE)
    setattr(source, field, value)
    with pytest.raises(common.MemoryError):
        graph.validate_capture([FACT], [], source, "event")


@pytest.mark.parametrize("link_type", sorted(graph.LINK_TYPES))
def test_allowed_stored_link_types(link_type):
    graph.validate_capture(
        [FACT], [graph.RelationInput("f1", "older", link_type)], SOURCE, "e"
    )


def test_rejected_fact_never_reaches_network(monkeypatch):
    payload = {
        "facts": [{"fact_key": "f1", "fact": "Keep this", "what": "password: value"}],
        "source": {"harness": "test", "conversation_id": "c"},
        "event_id": "e",
    }
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO(json.dumps(payload)))
    network = Mock(side_effect=AssertionError("must not embed"))
    monkeypatch.setattr(memory, "_embed", network)
    with pytest.raises(common.MemoryError):
        memory.cmd_save_nodes(SimpleNamespace(input=None))
    network.assert_not_called()


class Result(list):
    def single(self):
        return self[0] if self else None

    def consume(self):
        return None


class Session:
    def __init__(self, driver):
        self.driver = driver

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute_write(self, callback):
        pending = []
        new_links = []
        driver = self.driver

        class Transaction:
            def run(self, query, **params):
                pending.append((query, params))
                if driver.fail_at == len(pending):
                    raise RuntimeError("injected failure")
                if "r.link_id = $link_id" in query and "AS removed" in query:
                    return Result([{"removed": driver.insert_removed_count}])
                if "AS removed" in query:
                    return Result([{"removed": driver.removed_count}])
                if "AS state" in query:
                    return Result([{"state": {"revision": driver.revision + 1}}])
                if "e.fact_ids" in query:
                    return Result([{"fact_ids": []}]) if driver.duplicate else Result()
                if "e.link_ids" in query:
                    return (
                        Result([{"link_ids": ["saved-link"]}])
                        if driver.link_duplicate
                        else Result()
                    )
                if "RETURN r.link_id AS link_id LIMIT 2" in query:
                    return Result(driver.old_links)
                if "RETURN s.source_ref AS source_ref" in query:
                    return Result([{"source_ref": "source"}])
                if "startNode(r).node_id AS from_node_id" in query:
                    return Result(
                        driver.existing_links
                        + [
                            {
                                "link_id": item["link_id"],
                                "from_node_id": item["from_node_id"],
                            }
                            for item in new_links
                            if {item["from_node_id"], item["to_node_id"]}
                            == {params["from_id"], params["to_id"]}
                        ]
                    )
                if "CREATE (a)-[r:" in query:
                    new_links.append(params)
                if "RETURN n.node_id AS node_id, coalesce(n.fact_date" in query:
                    return (
                        Result(
                            [
                                {
                                    "node_id": driver.dedup_nodes[params["key"]],
                                    "fact_date": driver.dedup_dates.get(
                                        params["key"], ""
                                    ),
                                    "missing_date": params["key"]
                                    in driver.missing_dates,
                                }
                            ]
                        )
                        if params["key"] in driver.dedup_nodes
                        else Result()
                    )
                if "n.dedup_key IS NULL" in query:
                    return Result([{"node": n} for n in driver.legacy_nodes])
                if "n.status AS status" in query:
                    return (
                        Result([{"status": driver.target}])
                        if driver.target
                        else Result()
                    )
                if "properties(g) AS profile" in query and driver.stored:
                    return Result([{"profile": driver.stored}])
                if "AS id" in query:
                    return (
                        Result([{"id": "id"}])
                        if driver.target in {"active", "superseded"}
                        else Result()
                    )
                return Result()

        result = callback(Transaction())
        driver.committed.extend(pending)
        return result

    def run(self, query, **params):
        self.driver.outside.append((query, params))
        if query.startswith("SHOW INDEXES"):
            return Result(
                [
                    {
                        "type": "VECTOR",
                        "labelsOrTypes": ["Memory"],
                        "properties": [graph.vector_property(GEN)],
                        "options": {"indexConfig": {"vector.dimensions": 2}},
                    }
                ]
            )
        return Result()


class Driver:
    def __init__(
        self,
        *,
        fail_at=None,
        target="active",
        duplicate=False,
        revision=0,
        stored=None,
        link_duplicate=False,
        existing_links=None,
        dedup_nodes=None,
        dedup_dates=None,
        missing_dates=None,
        old_links=None,
        insert_removed_count=1,
        legacy_nodes=None,
        removed_count=0,
    ):
        self.fail_at = fail_at
        self.target = target
        self.duplicate = duplicate
        self.revision = revision
        self.stored = stored
        self.link_duplicate = link_duplicate
        self.existing_links = existing_links or []
        self.dedup_nodes = dedup_nodes or {}
        self.dedup_dates = dedup_dates or {}
        self.missing_dates = missing_dates or set()
        self.old_links = old_links or []
        self.insert_removed_count = insert_removed_count
        self.legacy_nodes = legacy_nodes or []
        self.removed_count = removed_count
        self.committed = []
        self.outside = []

    def session(self):
        return Session(self)


def save(driver, relations=None):
    return graph.MemoryStore(driver).save_nodes(
        [FACT], relations or [], SOURCE, "e", {"f1": [1, 0]}, PROFILE
    )


def insert_node(
    driver,
    *,
    old_type="UPDATES",
    from_type="EXTENDS",
    to_type="SUPPORTS",
    fact=None,
):
    fact = fact or graph.FactInput(
        "inserted", "The project moved to Pune on 2022-09-08.", fact_date="2022-09-08"
    )
    return graph.MemoryStore(driver).insert_node(
        fact=fact,
        from_node_id="earlier",
        to_node_id="later",
        old_relation_type=old_type,
        from_relation_type=from_type,
        from_evidence="The first link has support.",
        to_relation_type=to_type,
        to_evidence="The second link has support.",
        source=SOURCE,
        event_id="insert-event",
        vector=[1, 0],
        profile=PROFILE,
    )


def test_save_stores_fact_date_on_new_fact():
    dated = graph.FactInput(
        "f1", "The project opened on 2024-05-03.", fact_date="2024-05-03"
    )
    driver = Driver()
    graph.MemoryStore(driver).save_nodes(
        [dated], [], SOURCE, "e", {"f1": [1, 0]}, PROFILE
    )
    assert memory_creates(driver)[0]["fact_date"] == "2024-05-03"


def test_save_fills_unknown_date_on_reused_legacy_fact():
    key = graph._fact_identity(fact_values())
    driver = Driver(
        dedup_nodes={key: "existing"},
        missing_dates={key},
    )
    dated = copy.copy(FACT)
    dated.fact_date = "2024-05-03"
    result = graph.MemoryStore(driver).save_nodes(
        [dated], [], SOURCE, "e", {"f1": [1, 0]}, PROFILE
    )
    assert result["fact_ids"]["f1"] == "existing"
    assert any(
        "SET n.fact_date = $fact_date" in query and params["fact_date"] == "2024-05-03"
        for query, params in driver.committed
    )


def test_save_rejects_conflicting_known_fact_dates():
    key = graph._fact_identity(fact_values())
    driver = Driver(dedup_nodes={key: "existing"}, dedup_dates={key: "2023-01-01"})
    dated = copy.copy(FACT)
    dated.fact_date = "2024-01-01"
    with pytest.raises(common.MemoryError, match="fact_date_conflict"):
        graph.MemoryStore(driver).save_nodes(
            [dated], [], SOURCE, "e", {"f1": [1, 0]}, PROFILE
        )
    assert driver.committed == []


def test_old_results_include_empty_fact_date():
    result = graph._node_results(
        [
            {
                "node": {"node_id": "old", "fact": "An old fact."},
                "score": 0.9,
                "sources": [],
                "relations": [],
            }
        ],
        GEN,
    )
    assert result[0]["fact_date"] == ""


@pytest.mark.parametrize("old_type", sorted(graph.LINK_TYPES))
def test_insert_accepts_each_old_link_type(old_type):
    driver = Driver(old_links=[{"link_id": "old-link"}])
    result = insert_node(driver, old_type=old_type)
    assert result["status"] == "saved"
    assert result["removed_link_id"] == "old-link"


@pytest.mark.parametrize("from_type", sorted(graph.LINK_TYPES))
@pytest.mark.parametrize("to_type", sorted(graph.LINK_TYPES))
def test_insert_accepts_each_pair_of_replacement_types(from_type, to_type):
    driver = Driver(old_links=[{"link_id": "old-link"}])
    insert_node(driver, from_type=from_type, to_type=to_type)
    links = [params for query, params in driver.committed if "CREATE (a)-[r:" in query]
    assert [link["updates"] for link in links] == [
        from_type == "UPDATES",
        to_type == "UPDATES",
    ]


def test_insert_replaces_only_the_exact_directed_link():
    driver = Driver(old_links=[{"link_id": "old-link"}])
    result = insert_node(driver, old_type="CONTRADICTS")
    removal = next(
        (query, params)
        for query, params in driver.committed
        if "WHERE r.link_id = $link_id" in query
    )
    assert "-[r:CONTRADICTS]->" in removal[0]
    assert removal[1] == {
        "from_id": "earlier",
        "to_id": "later",
        "link_id": "old-link",
    }
    assert result["created_links"] == 2
    assert len(result["link_ids"]) == 2


def test_insert_rejects_missing_old_link_without_writes():
    driver = Driver()
    with pytest.raises(common.MemoryError, match="exact directed link"):
        insert_node(driver)
    assert driver.committed == []


def test_insert_rejects_reused_endpoint_fact_without_writes():
    fact = graph.FactInput(
        "inserted", "The project moved to Pune on 2022-09-08.", fact_date="2022-09-08"
    )
    key = graph._fact_identity(graph.asdict(fact))
    driver = Driver(
        old_links=[{"link_id": "old-link"}],
        dedup_nodes={key: "earlier"},
        dedup_dates={key: "2022-09-08"},
    )
    with pytest.raises(common.MemoryError, match="matches an endpoint"):
        insert_node(driver, fact=fact)
    assert driver.committed == []


def test_insert_event_replay_does_not_restore_links():
    driver = Driver(duplicate=True)
    assert insert_node(driver) == {"status": "duplicate", "fact_ids": {}}
    assert not any("DELETE r" in query for query, _ in driver.committed)
    assert not any("CREATE (a)-[r:" in query for query, _ in driver.committed)


def test_insert_transaction_rolls_back_every_write():
    complete = Driver(old_links=[{"link_id": "old-link"}])
    insert_node(complete)
    for fail_at in range(1, len(complete.committed) + 1):
        driver = Driver(fail_at=fail_at, old_links=[{"link_id": "old-link"}])
        with pytest.raises(RuntimeError, match="injected failure"):
            insert_node(driver)
        assert driver.committed == []


def test_save_uses_one_write_transaction():
    driver = Driver()
    assert save(driver)["status"] == "saved"
    assert not driver.outside
    assert any("CREATE (e:CaptureEvent" in query for query, _ in driver.committed)


def test_save_links_two_new_facts_in_one_transaction():
    driver = Driver()
    result = graph.MemoryStore(driver).save_nodes(
        [FACT, graph.FactInput("f2", "The graph stores directed links.")],
        [graph.RelationInput("f1", "", "EXTENDS", to_fact_key="f2")],
        SOURCE,
        "e",
        {"f1": [1, 0], "f2": [0, 1]},
        PROFILE,
    )
    assert result["created"] == 2
    assert any("CREATE (a)-[r:EXTENDS]" in query for query, _ in driver.committed)
    assert not any(
        "RETURN n.status AS status" in query and params.get("id") == ""
        for query, params in driver.committed
    )


@pytest.mark.parametrize("fail_at", range(1, 9))
def test_save_failure_does_not_commit(fail_at):
    driver = Driver(fail_at=fail_at)
    with pytest.raises(RuntimeError):
        save(driver)
    assert driver.committed == []
    assert not driver.outside


@pytest.mark.parametrize("target", [None, "deleted"])
def test_missing_or_deleted_relation_target_rolls_back(target):
    driver = Driver(target=target)
    with pytest.raises(common.MemoryError):
        save(driver, [graph.RelationInput("f1", "older", "UPDATES")])
    assert driver.committed == []


def test_duplicate_event_has_no_fact_writes():
    driver = Driver(duplicate=True)
    assert save(driver)["status"] == "duplicate"
    assert not any("CREATE (n:Memory)" in query for query, _ in driver.committed)


def test_only_updates_supersedes():
    for link_type in graph.LINK_TYPES:
        driver = Driver()
        save(driver, [graph.RelationInput("f1", "older", link_type)])
        params = next(p for q, p in driver.committed if "CREATE (a)-[r:" in q)
        assert params["updates"] == (link_type == "UPDATES")


def test_rebuild_failure_keeps_old_properties():
    driver = Driver(fail_at=3)
    with pytest.raises(RuntimeError):
        graph.MemoryStore(driver).replace_vectors(
            0, [{"node_id": "old"}], [[1, 0]], PROFILE
        )
    assert not driver.committed


def test_rebuild_rejects_changed_graph():
    driver = Driver(revision=4)
    with pytest.raises(common.MemoryError):
        graph.MemoryStore(driver).replace_vectors(
            0, [{"node_id": "old"}], [[1, 0]], PROFILE
        )
    assert not driver.committed


def test_rebuild_uses_distinct_vector_property():
    driver = Driver()
    graph.MemoryStore(driver).replace_vectors(
        0, [{"node_id": "old"}], [[1, 0]], PROFILE
    )
    query = next(q for q, _ in driver.committed if "SET n." in q)
    assert graph.vector_property(GEN) in query
    assert "SET n.vector =" not in query


def test_index_targets_memory_vector():
    driver = Driver()
    graph.MemoryStore(driver).ensure_vector_index(GEN, 2)
    query = driver.outside[0][0]
    assert "CREATE VECTOR INDEX" in query
    assert "(n:Memory)" in query
    assert "ON (n.vector_gen_" in query
    assert "db.awaitIndex" in driver.outside[2][0]


@pytest.mark.parametrize(
    "system,expected",
    [("Windows", "Memory"), ("Darwin", "Memory"), ("Linux", "memory")],
)
def test_platform_paths(monkeypatch, system, expected):
    monkeypatch.setattr(common.platform, "system", lambda: system)
    assert all(p.name == expected for p in common.host_dirs())


def test_private_files_and_no_overwrite(tmp_path):
    path = tmp_path / "export.json"
    common.write_json(path, {"a": 1})
    assert common.read_json(path) == {"a": 1}
    with pytest.raises(common.MemoryError):
        common.write_json(path, {"a": 2})
    assert common.read_json(path) == {"a": 1}


def test_plaintext_keyring_rejected(monkeypatch):
    backend = type(
        "Plaintext", (), {"__module__": "keyrings.alt.file", "priority": 1}
    )()
    monkeypatch.setitem(
        sys.modules, "keyring", SimpleNamespace(get_keyring=lambda: backend)
    )
    with pytest.raises(common.MemoryError, match="storage_unavailable"):
        common.native_keyring()


def test_keyring_read_failure_stops_request(monkeypatch):
    backend = Mock()
    backend.get_password.side_effect = RuntimeError("private")
    monkeypatch.setattr(common, "native_keyring", lambda: backend)
    with pytest.raises(common.MemoryError, match="storage_unavailable"):
        common.read_key("key")


def test_endpoint_change_is_staged(monkeypatch):
    original = {"embedding": PROFILE.copy()}
    monkeypatch.setattr(memory, "load_config", lambda: copy.deepcopy(original))
    saved = []
    monkeypatch.setattr(memory, "save_config", saved.append)
    monkeypatch.setattr(embedding, "check_base_url", lambda url: url)
    memory.cmd_set_embedding(
        SimpleNamespace(base_url="https://other.example/v1", model="other")
    )
    assert saved[0]["embedding"] == PROFILE
    assert saved[0]["pending_embedding"]["model"] == "other"


def test_json_error_output_has_no_input(monkeypatch, capsys):
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO("PRIVATE invalid JSON"))
    assert memory.main(["save_nodes"]) == 1
    assert "PRIVATE" not in capsys.readouterr().err


def fake_plan(monkeypatch, tmp_path):
    host = {
        "os": "Linux",
        "version": "26.04",
        "cpu": "x86_64",
        "python": sys.executable,
        "uv": "/uv",
        "java": None,
        "java_version": "",
        "config_dir": str(tmp_path / "config"),
        "data_dir": str(tmp_path / "data"),
        "existing_install": False,
        "neo4j_on_path": None,
        "bolt_in_use": False,
        "http_in_use": False,
        "user": 1000,
    }
    monkeypatch.setattr(setup, "detect_host", lambda: host.copy())
    monkeypatch.setattr(setup, "_checksum", lambda url: "a" * 64)
    monkeypatch.setattr(
        setup, "_java_artifact", lambda host: {"kind": "java", "sha256": "b" * 64}
    )
    return host


def test_plan_repeatable_across_process_state(monkeypatch, tmp_path):
    fake_plan(monkeypatch, tmp_path)
    before = list(tmp_path.iterdir())
    first, second = setup.plan_setup(), setup.plan_setup()
    assert first == second
    assert list(tmp_path.iterdir()) == before
    assert "_plans" not in vars(setup)


def test_setup_changed_host_refuses_before_changes(monkeypatch, tmp_path):
    host = fake_plan(monkeypatch, tmp_path)
    plan = setup.plan_setup()
    host["existing_install"] = True
    with pytest.raises(common.MemoryError, match="plan_changed"):
        setup.apply_setup(plan["plan_id"], plan["digest"])
    assert not list(tmp_path.iterdir())


def test_setup_wrong_digest_refuses_before_changes(monkeypatch, tmp_path):
    fake_plan(monkeypatch, tmp_path)
    plan = setup.plan_setup()
    with pytest.raises(common.MemoryError):
        setup.apply_setup(plan["plan_id"], "wrong")
    assert not list(tmp_path.iterdir())


def test_pins_read_from_entry_script():
    assert setup.script_packages() == ["neo4j==5.27.0", "keyring==25.6.0"]


@pytest.mark.parametrize("status", [301, 302, 307, 308, 401, 500])
def test_embedding_refuses_redirects_and_errors(monkeypatch, status):
    connection = Mock()
    connection.getresponse.return_value.status = status
    monkeypatch.setattr(embedding, "_addresses", lambda *args: ["127.0.0.1"])
    monkeypatch.setattr(
        embedding.socket, "create_connection", Mock(return_value=Mock())
    )
    monkeypatch.setattr(
        embedding.http.client, "HTTPConnection", Mock(return_value=connection)
    )
    with pytest.raises(embedding.EmbeddingError):
        embedding.embed(["fact"], "http://localhost/v1", "test")
    assert connection.request.call_count == 1
    connection.close.assert_called_once()


def test_embedding_connects_to_checked_address(monkeypatch):
    connection = Mock()
    response = connection.getresponse.return_value
    response.status = 200
    response.read.return_value = json.dumps(
        {"model": "test", "data": [{"index": 0, "embedding": [1, 0]}]}
    ).encode()
    connect = Mock(return_value=Mock())
    resolve = Mock(return_value=["192.168.1.2"])
    monkeypatch.setattr(embedding, "_addresses", resolve)
    monkeypatch.setattr(embedding.socket, "create_connection", connect)
    monkeypatch.setattr(
        embedding.http.client, "HTTPConnection", Mock(return_value=connection)
    )
    assert embedding.embed(
        ["fact"], "http://host.local:11434/v1", "test", expected_size=2
    ) == [[1, 0]]
    connect.assert_called_once_with(("192.168.1.2", 11434), timeout=30)
    assert resolve.call_count == 1
    assert json.loads(connection.request.call_args.args[2])["input"] == ["fact"]


@pytest.mark.parametrize(
    "payload",
    [
        {"model": "other", "data": []},
        {"model": "test", "data": [{"index": 0, "embedding": [1]}]},
        {"model": "test", "data": [{"index": 1, "embedding": [1, 0]}]},
        {"model": "test", "data": [{"embedding": [1, 0]}]},
        [],
    ],
)
def test_embedding_checks_response_model_indexes_and_size(monkeypatch, payload):
    connection = Mock()
    connection.getresponse.return_value.status = 200
    connection.getresponse.return_value.read.return_value = json.dumps(payload).encode()
    monkeypatch.setattr(embedding, "_addresses", lambda *args: ["127.0.0.1"])
    monkeypatch.setattr(
        embedding.socket, "create_connection", Mock(return_value=Mock())
    )
    monkeypatch.setattr(
        embedding.http.client, "HTTPConnection", Mock(return_value=connection)
    )
    with pytest.raises(embedding.EmbeddingError):
        embedding.embed(["fact"], "http://localhost/v1", "test", expected_size=2)


def test_https_keeps_original_tls_name(monkeypatch):
    connection = Mock()
    connection.getresponse.return_value.status = 500
    context = Mock()
    monkeypatch.setattr(embedding, "_addresses", lambda *args: ["1.1.1.1"])
    monkeypatch.setattr(
        embedding.socket, "create_connection", Mock(return_value=Mock())
    )
    monkeypatch.setattr(embedding.ssl, "create_default_context", lambda: context)
    monkeypatch.setattr(
        embedding.http.client, "HTTPConnection", Mock(return_value=connection)
    )
    with pytest.raises(embedding.EmbeddingError):
        embedding.embed(["fact"], "https://host.example/v1", "test")
    assert context.wrap_socket.call_args.kwargs == {"server_hostname": "host.example"}


def test_export_does_not_change_parent_permissions(tmp_path):
    parent = tmp_path / "existing"
    parent.mkdir(mode=0o755)
    before = parent.stat().st_mode
    common.write_json(parent / "export.json", {"nodes": []})
    assert parent.stat().st_mode == before
    assert (parent / "export.json").stat().st_mode & 0o077 == 0


def test_symlink_export_refused(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    link = tmp_path / "link"
    link.symlink_to(target, target_is_directory=True)
    with pytest.raises(common.MemoryError):
        common.write_json(link / "export.json", {})


def test_correction_uses_real_source_and_event(monkeypatch):
    payload = {
        "node_id": "older",
        "facts": [{"fact_key": "f1", "fact": "new fact"}],
        "source": {"harness": "real", "conversation_id": "chat"},
        "event_id": "new-event",
    }
    captured = []
    store = Mock()
    store.profile.return_value = PROFILE.copy()
    store.save_nodes.side_effect = lambda *args: (
        captured.append(args) or {"status": "saved"}
    )
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO(json.dumps(payload)))
    monkeypatch.setattr(memory, "load_config", dict)
    monkeypatch.setattr(memory, "_driver", lambda: None)
    monkeypatch.setattr(memory, "MemoryStore", lambda _: store)
    monkeypatch.setattr(memory, "_embed", lambda *args: [[1, 0]])
    memory.cmd_save_nodes(SimpleNamespace(input=None, correction=True))
    assert captured[0][2].harness == "real"
    assert captured[0][3] == "new-event"
    assert captured[0][1][0].relation_type == "UPDATES"


def test_key_command_creates_reference(monkeypatch):
    profile = PROFILE.copy()
    profile["api_key_ref"] = ""
    config = {"embedding": profile}
    saved = []
    keys = []
    monkeypatch.setattr(memory, "load_config", lambda: config)
    monkeypatch.setattr(memory, "hidden_input", lambda prompt: "test-credential")
    monkeypatch.setattr(memory, "write_key", lambda *args: keys.append(args))
    monkeypatch.setattr(memory, "save_config", saved.append)
    memory.cmd_set_embedding_key(SimpleNamespace())
    assert keys[0][0] == saved[0]["embedding"]["api_key_ref"]
    assert "test-credential" not in json.dumps(saved)


def test_runtime_uses_uv_and_secret_stdin(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(setup.shutil, "which", lambda name: "/uv")
    monkeypatch.setattr(
        setup, "_run", lambda command, **kwargs: calls.append((command, kwargs))
    )
    setup._runtime(tmp_path / "python", "store-key", "test-password")
    command, kwargs = calls[0]
    assert command[0:2] == ["/uv", "run"]
    assert "test-password" not in " ".join(command)
    assert b"test-password" in kwargs["input"]
    assert "env" not in kwargs


@pytest.mark.parametrize("system", ["Linux", "Darwin", "Windows"])
def test_setup_flow_writes_loopback_and_no_password_argument(
    monkeypatch, tmp_path, system
):
    host = fake_plan(monkeypatch, tmp_path)
    host["os"] = system
    plan = {
        "host": host,
        "plan_id": "id",
        "digest": "digest",
        "blocked_reasons": [],
        "packages": [],
        "artifacts": [{"kind": "neo4j"}, {"kind": "java"}],
    }
    monkeypatch.setattr(setup, "plan_setup", lambda: copy.deepcopy(plan))
    monkeypatch.setattr(setup, "hidden_input", lambda prompt: "test-password-long")
    monkeypatch.setenv("SystemRoot", str(tmp_path / "Windows"))
    calls, runtime, services = [], [], []

    def extract(artifact, destination):
        destination.mkdir()
        if artifact["kind"] == "neo4j":
            (destination / "conf").mkdir()

    monkeypatch.setattr(setup, "_archive", extract)
    monkeypatch.setattr(setup, "_run", lambda command, **kwargs: calls.append(command))
    monkeypatch.setattr(setup, "_runtime", lambda *args: runtime.append(args))
    monkeypatch.setattr(setup, "_service", lambda *args: services.append(args))
    result = setup.apply_setup("id", "digest")
    assert result["status"] == "ok"
    config = (Path(host["data_dir"]) / "neo4j/conf/neo4j.conf").read_text()
    assert "server.bolt.listen_address=127.0.0.1:7687" in config
    assert "server.http.enabled=false" in config
    assert "server.windows_service_name=memory-neo4j" in config
    assert "test-password-long" not in repr(calls)
    assert runtime[-1][1:] == ("initialize", "test-password-long")
    assert services[-1][1] == "start"
    if system == "Windows":
        assert any("NT AUTHORITY\\LocalService" in command for command in calls)
        acl_calls = [command for command in calls if command[0].endswith("icacls.exe")]
        modify_targets = {
            command[1] for command in acl_calls if "*S-1-5-19:(OI)(CI)M" in command
        }
        home = Path(host["data_dir"]) / "neo4j"
        assert modify_targets == {str(home / name) for name in ("data", "logs", "run")}
        assert any(
            command[1] == str(home) and "*S-1-5-19:(OI)(CI)RX" in command
            for command in acl_calls
        )


def test_setup_failure_stops_database_and_reports_completed_actions(
    monkeypatch, tmp_path
):
    host = fake_plan(monkeypatch, tmp_path)
    plan = {
        "host": host,
        "plan_id": "id",
        "digest": "digest",
        "blocked_reasons": [],
        "packages": [],
        "artifacts": [{"kind": "neo4j"}],
    }
    monkeypatch.setattr(setup, "plan_setup", lambda: plan)
    monkeypatch.setattr(setup, "hidden_input", lambda prompt: "test-password-long")
    monkeypatch.setattr(setup, "_run", Mock())

    def extract(artifact, destination):
        (destination / "conf").mkdir(parents=True)

    monkeypatch.setattr(setup, "_archive", extract)

    def runtime(python, command, password=None):
        if command == "initialize":
            raise RuntimeError("PRIVATE")

    monkeypatch.setattr(setup, "_runtime", runtime)
    services = []
    monkeypatch.setattr(
        setup, "_service", lambda plan, action, env: services.append(action)
    )
    result = setup.apply_setup("id", "digest")
    assert result["status"] == "failed"
    assert result["failed_step"] == "initialize_database"
    assert result["code"] == "operation_failed"
    assert services == ["start", "stop"]
    assert "PRIVATE" not in json.dumps(result)
    assert result["completed"]


@pytest.mark.parametrize("fail_at", range(1, 11))
def test_link_save_failure_never_commits_partial_nodes_or_state(fail_at):
    driver = Driver(fail_at=fail_at)
    with pytest.raises(RuntimeError):
        save(driver, [graph.RelationInput("f1", "older", "UPDATES")])
    assert not driver.committed
    assert not driver.outside


def test_new_vector_size_rejected_before_save_transaction():
    driver = Driver()
    with pytest.raises(common.MemoryError):
        graph.MemoryStore(driver).save_nodes(
            [FACT], [], SOURCE, "e", {"f1": [1]}, PROFILE
        )
    assert not driver.committed


def test_rebuild_keeps_all_old_generation_properties():
    driver = Driver()
    graph.MemoryStore(driver).replace_vectors(
        0, [{"node_id": "old"}], [[1, 0]], PROFILE
    )
    writes = "\n".join(query for query, _ in driver.committed)
    assert "REMOVE" not in writes
    assert "SET n =" not in writes
    assert "SET n.vector =" not in writes


@pytest.mark.parametrize("operation", ["save_nodes", "insert_node"])
def test_safe_error_on_unknown_commit_result(monkeypatch, capsys, operation):
    def lost_ack(args):
        raise RuntimeError("private connection detail")

    parser = Mock()
    parser.parse_args.return_value = SimpleNamespace(func=lost_ack, command=operation)
    monkeypatch.setattr(memory, "build_parser", lambda: parser)
    assert memory.main([operation]) == 1
    error = json.loads(capsys.readouterr().err)
    assert "no success confirmed" in error["error"]
    assert "private connection detail" not in error["error"]
    if operation == "insert_node":
        assert "same event ID" in error["next_step"]


def test_export_failure_does_not_create_partial_destination(monkeypatch, tmp_path):
    def failed_link(*args):
        raise OSError("full filesystem")

    monkeypatch.setattr(common.os, "link", failed_link)
    path = tmp_path / "export.json"
    with pytest.raises(OSError):
        common.write_json(path, {"nodes": ["private"]})
    assert not path.exists()
    assert not list(tmp_path.iterdir())


def test_windows_acl_uses_literal_path_and_replaces_access_list(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setenv("SystemRoot", str(tmp_path))
    monkeypatch.setattr(
        common.subprocess,
        "run",
        lambda command, **kwargs: calls.append((command, kwargs)),
    )
    path = tmp_path / "file with $special.json"
    common._windows_acl(path, apply=True)
    command, kwargs = calls[0]
    assert str(path) not in " ".join(command)
    assert kwargs["env"]["MEMORY_ACL_PATH"] == str(path)
    assert "RemoveAccessRuleSpecific" in command[-1]
    assert "Set-Acl -LiteralPath" in command[-1]


def test_find_returns_sources_vector_and_relations():
    driver = MagicMock()
    driver.session.return_value.__enter__.return_value.run.return_value = Result(
        [
            {
                "node": {
                    "node_id": "n",
                    "fact": "f",
                    graph.vector_property(GEN): [1, 0],
                },
                "sources": [{"source_ref": "s"}],
                "score": 0.9,
                "relations": [{"relation_with": "older", "relation_type": "EXTENDS"}],
            }
        ]
    )
    row = graph.MemoryStore(driver).find([1, 0], 10, GEN)[0]
    assert row["sources"][0]["source_ref"] == "s"
    assert row["vector"] == [1, 0]
    assert row["relations"][0]["relation_with"] == "older"


def test_imports_have_no_runtime_setup_actions():
    import ast

    scripts = Path(__file__).resolve().parents[1] / "scripts"
    for path in scripts.glob("*.py"):
        tree = ast.parse(path.read_text())
        for statement in tree.body:
            if isinstance(statement, ast.Expr) and isinstance(
                statement.value, ast.Call
            ):
                pytest.fail(f"Import-time call in {path.name}")


def test_existing_generation_cannot_change_model_or_size():
    driver = Driver(stored={**PROFILE, "size": 3})
    with pytest.raises(common.MemoryError, match="profile_changed"):
        save(driver)
    assert not driver.committed


def test_existing_index_wrong_size_is_rejected():
    driver = Driver()
    with pytest.raises(common.MemoryError, match="invalid_index"):
        graph.MemoryStore(driver).ensure_vector_index(GEN, 3)


@pytest.mark.parametrize("active", [False, True])
def test_latest_setting_used_only_before_first_saved_fact(monkeypatch, active):
    config = {}

    def persist(value):
        config.clear()
        config.update(copy.deepcopy(value))

    monkeypatch.setattr(memory, "load_config", lambda: copy.deepcopy(config))
    monkeypatch.setattr(memory, "save_config", persist)
    monkeypatch.setattr(embedding, "check_base_url", lambda url: url)
    memory.cmd_set_embedding(
        SimpleNamespace(base_url="https://first.example/v1", model="first")
    )
    memory.cmd_set_embedding(
        SimpleNamespace(base_url="https://second.example/v1", model="second")
    )
    driver = MagicMock()
    driver.session.return_value.__enter__.return_value.run.return_value = Result(
        [{"profile": PROFILE.copy()}] if active else []
    )
    selected = graph.MemoryStore(driver).profile(
        config["embedding"], pending=config["pending_embedding"]
    )
    assert selected["model"] == (PROFILE["model"] if active else "second")
    assert selected["base_url"] == (
        PROFILE["base_url"] if active else "https://second.example/v1"
    )


@pytest.mark.parametrize("action", ["start", "stop", "windows-service install"])
def test_windows_service_action_is_inside_one_command(monkeypatch, tmp_path, action):
    calls = []
    monkeypatch.setenv("SystemRoot", str(tmp_path / "Windows"))
    monkeypatch.setattr(
        setup, "_run", lambda command, **kwargs: calls.append((command, kwargs))
    )
    home = tmp_path / "Memory with $space"
    env = {"NEO4J_HOME": str(home)}
    setup._service({"host": {"os": "Windows", "data_dir": str(tmp_path)}}, action, env)
    command, kwargs = calls[0]
    assert command[-2] == "-Command"
    assert command[-1].endswith("exit $LASTEXITCODE")
    assert f"& $p {action};" in command[-1]
    assert str(home) not in command[-1]
    assert kwargs["env"] == env


def test_windows_service_refuses_unapproved_action(monkeypatch, tmp_path):
    run = Mock()
    monkeypatch.setenv("SystemRoot", str(tmp_path))
    monkeypatch.setattr(setup, "_run", run)
    with pytest.raises(common.MemoryError):
        setup._service(
            {"host": {"os": "Windows", "data_dir": str(tmp_path)}},
            "start; unwanted",
            {},
        )
    run.assert_not_called()


@pytest.mark.parametrize("command", ["save_nodes", "find", "status"])
def test_commands_pass_latest_pending_profile_for_empty_graph(monkeypatch, command):
    pending = {**PROFILE, "generation": "gen_" + "b" * 32, "model": "latest"}
    driver = MagicMock()
    driver.session.return_value.__enter__.return_value.run.return_value = Result()
    store = graph.MemoryStore(driver)
    store.ensure_schema = Mock()
    store.ensure_vector_index = Mock()
    store.save_nodes = Mock(return_value={"status": "saved"})
    store.find = Mock(return_value=[])
    monkeypatch.setattr(memory, "MemoryStore", lambda value: store)
    monkeypatch.setattr(memory, "_driver", lambda: driver)
    monkeypatch.setattr(
        memory,
        "load_config",
        lambda: {"embedding": PROFILE, "pending_embedding": pending},
    )
    used = []
    monkeypatch.setattr(
        memory, "_embed", lambda texts, profile: used.append(profile) or [[1, 0]]
    )
    if command == "save_nodes":
        payload = {
            "facts": [{"fact_key": "f1", "fact": "test fact"}],
            "source": {"harness": "test", "conversation_id": "chat"},
            "event_id": "event",
        }
        monkeypatch.setattr(memory.sys, "stdin", io.StringIO(json.dumps(payload)))
        memory.cmd_save_nodes(SimpleNamespace(input=None, correction=False))
        assert used[0]["model"] == "latest"
    elif command == "find":
        memory.cmd_find(SimpleNamespace(query="test fact", limit=10))
        assert used[0]["model"] == "latest"
    else:
        assert memory.cmd_status(SimpleNamespace())["embedding_model"] == "latest"


@pytest.mark.parametrize("link_type", sorted(graph.LINK_TYPES))
@pytest.mark.parametrize("incoming", [False, True])
def test_save_accepts_each_link_type_in_either_direction(link_type, incoming):
    fields = {
        "to_fact_key" if incoming else "from_fact_key": "f1",
        "relation_with": "older",
        "relation_type": link_type,
    }
    driver = Driver()
    result = save(driver, [graph.RelationInput(**fields)])
    writes = [
        (query, params)
        for query, params in driver.committed
        if "CREATE (a)-[r:" in query
    ]
    assert len(writes) == 1
    query, params = writes[0]
    new_id = result["fact_ids"]["f1"]
    assert params["from_node_id"] == ("older" if incoming else new_id)
    assert params["to_node_id"] == (new_id if incoming else "older")
    assert params["updates"] == (link_type == "UPDATES")
    assert "SET b.status = 'superseded'" in query
    assert "SET a.status" not in query
    assert not driver.outside


@pytest.mark.parametrize(
    "fields",
    [
        {},
        {"from_fact_key": "f1", "to_fact_key": "f1"},
        {"to_fact_key": "missing"},
        {"to_fact_key": None},
        {"to_fact_key": "password: bad"},
    ],
)
def test_capture_rejects_missing_ambiguous_or_unsafe_new_endpoint(fields):
    relation = graph.RelationInput(
        relation_with="older", relation_type="SUPPORTS", **fields
    )
    with pytest.raises(common.MemoryError):
        graph.validate_capture([FACT], [relation], SOURCE, "event")


@pytest.mark.parametrize("second", ["from_fact_key", "to_fact_key"])
def test_capture_rejects_duplicate_and_reverse_pair_before_embedding(
    monkeypatch, second
):
    payload = {
        "facts": [{"fact_key": "f1", "fact": "The project uses a graph."}],
        "relations": [
            {
                "from_fact_key": "f1",
                "relation_with": "older",
                "relation_type": "SUPPORTS",
            },
            {second: "f1", "relation_with": "older", "relation_type": "SUPPORTS"},
        ],
        "source": {"harness": "test", "conversation_id": "chat"},
        "event_id": "event",
    }
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO(json.dumps(payload)))
    embed = Mock(side_effect=AssertionError("must reject before embedding"))
    driver = Mock(side_effect=AssertionError("must reject before database access"))
    monkeypatch.setattr(memory, "_embed", embed)
    monkeypatch.setattr(memory, "_driver", driver)
    with pytest.raises(common.MemoryError, match="duplicate"):
        memory.cmd_save_nodes(SimpleNamespace(input=None, correction=False))
    embed.assert_not_called()
    driver.assert_not_called()


def test_mixed_directions_share_one_save_without_mirrored_edges():
    driver = Driver()
    second = graph.FactInput("f2", "The project has a second fact.")
    relations = [
        graph.RelationInput("f1", "older-a", "EXTENDS"),
        graph.RelationInput(
            to_fact_key="f2", relation_with="older-b", relation_type="SUPPORTS"
        ),
    ]
    result = graph.MemoryStore(driver).save_nodes(
        [FACT, second], relations, SOURCE, "e", {"f1": [1, 0], "f2": [0, 1]}, PROFILE
    )
    edges = [p for q, p in driver.committed if "CREATE (a)-[r:" in q]
    assert [(p["from_node_id"], p["to_node_id"]) for p in edges] == [
        (result["fact_ids"]["f1"], "older-a"),
        ("older-b", result["fact_ids"]["f2"]),
    ]
    assert len([q for q, _ in driver.committed if "CREATE (e:CaptureEvent" in q]) == 1
    assert not driver.outside


@pytest.mark.parametrize("fail_at", range(1, 11))
def test_incoming_link_failure_rolls_back_entire_save(fail_at):
    driver = Driver(fail_at=fail_at)
    with pytest.raises(RuntimeError):
        save(
            driver,
            [
                graph.RelationInput(
                    to_fact_key="f1", relation_with="older", relation_type="UPDATES"
                )
            ],
        )
    assert not driver.committed
    assert not driver.outside


@pytest.mark.parametrize("state", [None, "deleted"])
def test_incoming_link_rejects_missing_or_deleted_existing_source(state):
    driver = Driver(target=state)
    with pytest.raises(common.MemoryError):
        save(
            driver,
            [
                graph.RelationInput(
                    to_fact_key="f1", relation_with="older", relation_type="SUPPORTS"
                )
            ],
        )
    assert not driver.committed


def test_incoming_link_replay_does_not_add_another_edge():
    driver = Driver(duplicate=True)
    assert (
        save(
            driver,
            [
                graph.RelationInput(
                    to_fact_key="f1", relation_with="older", relation_type="SUPPORTS"
                )
            ],
        )["status"]
        == "duplicate"
    )
    assert not any("CREATE (a)-[r:" in query for query, _ in driver.committed)


@pytest.mark.parametrize("link_type", sorted(graph.LINK_TYPES))
def test_link_nodes_saves_only_requested_existing_relation(link_type):
    driver = Driver()
    result = graph.MemoryStore(driver).link_nodes(
        [
            graph.ExistingRelationInput(
                "older-a", "older-b", link_type, "Later evidence."
            )
        ],
        "test",
        "event",
    )
    assert result["status"] == "saved"
    assert result["created"] == 1 and result["reused"] == 0
    writes = [(q, p) for q, p in driver.committed if "CREATE (a)-[r:" in q]
    assert len(writes) == 1
    assert writes[0][1]["from_node_id"] == "older-a"
    assert writes[0][1]["to_node_id"] == "older-b"
    assert writes[0][1]["updates"] == (link_type == "UPDATES")
    assert any("CREATE (e:LinkEvent" in q for q, _ in driver.committed)
    assert not any(
        "CREATE (n:Memory)" in q or "EmbeddingGeneration" in q
        for q, _ in driver.committed
    )
    assert not driver.outside


@pytest.mark.parametrize("fail_at", range(1, 6))
def test_link_nodes_failure_rolls_back_batch_and_marker(fail_at):
    driver = Driver(fail_at=fail_at)
    with pytest.raises(RuntimeError):
        graph.MemoryStore(driver).link_nodes(
            [graph.ExistingRelationInput("a", "b", "SUPPORTS")], "test", "event"
        )
    assert not driver.committed


def test_link_nodes_second_edge_failure_rolls_back_first_edge():
    driver = Driver(fail_at=6)
    with pytest.raises(RuntimeError):
        graph.MemoryStore(driver).link_nodes(
            [
                graph.ExistingRelationInput("a", "b", "SUPPORTS"),
                graph.ExistingRelationInput("b", "c", "EXTENDS"),
            ],
            "test",
            "event",
        )
    assert not driver.committed


@pytest.mark.parametrize("state", [None, "deleted"])
def test_link_nodes_rejects_missing_or_deleted_endpoints(state):
    driver = Driver(target=state)
    with pytest.raises(common.MemoryError):
        graph.MemoryStore(driver).link_nodes(
            [graph.ExistingRelationInput("a", "b", "SUPPORTS")], "test", "event"
        )
    assert not driver.committed


def test_link_nodes_reuses_exact_existing_link_without_changing_evidence():
    driver = Driver(existing_links=[{"link_id": "existing", "from_node_id": "a"}])
    result = graph.MemoryStore(driver).link_nodes(
        [graph.ExistingRelationInput("a", "b", "SUPPORTS", "New evidence.")],
        "test",
        "event",
    )
    assert result == {
        "status": "saved",
        "link_ids": ["existing"],
        "created": 0,
        "reused": 1,
    }
    assert not any(
        "CREATE (a)-[r:" in q or "SET r.evidence" in q for q, _ in driver.committed
    )


def test_link_nodes_rejects_existing_reverse_copy():
    driver = Driver(existing_links=[{"link_id": "existing", "from_node_id": "b"}])
    with pytest.raises(common.MemoryError, match="reverse"):
        graph.MemoryStore(driver).link_nodes(
            [graph.ExistingRelationInput("a", "b", "SUPPORTS")], "test", "event"
        )
    assert not driver.committed


def test_link_nodes_replay_does_not_recreate_deleted_links():
    driver = Driver(link_duplicate=True, target="deleted")
    result = graph.MemoryStore(driver).link_nodes(
        [graph.ExistingRelationInput("a", "b", "SUPPORTS")], "test", "event"
    )
    assert result == {"status": "duplicate", "link_ids": ["saved-link"]}
    assert not any("CREATE (a)-[r:" in q for q, _ in driver.committed)


@pytest.mark.parametrize(
    "fields",
    [
        {"from_node_id": "a", "to_node_id": "a", "relation_type": "SUPPORTS"},
        {"from_node_id": "", "to_node_id": "b", "relation_type": "SUPPORTS"},
        {"from_node_id": "a", "to_node_id": "b", "relation_type": "CUSTOM"},
        {
            "from_node_id": "a",
            "to_node_id": "b",
            "relation_type": "SUPPORTS",
            "evidence": "token: private",
        },
    ],
)
def test_link_nodes_rejects_invalid_input_before_database(fields, monkeypatch):
    payload = {"harness": "test", "event_id": "event", "relations": [fields]}
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO(json.dumps(payload)))
    driver = Mock(side_effect=AssertionError("must not open database"))
    monkeypatch.setattr(memory, "_driver", driver)
    with pytest.raises(common.MemoryError):
        memory.cmd_link_nodes(SimpleNamespace(input=None))
    driver.assert_not_called()


def test_link_nodes_rejects_reverse_pair_in_one_batch():
    driver = Driver()
    with pytest.raises(common.MemoryError, match="duplicate"):
        graph.MemoryStore(driver).link_nodes(
            [
                graph.ExistingRelationInput("a", "b", "SUPPORTS"),
                graph.ExistingRelationInput("b", "a", "SUPPORTS"),
            ],
            "test",
            "event",
        )
    assert not driver.committed


def test_link_nodes_command_needs_no_embedding_service(monkeypatch):
    payload = {
        "harness": "test",
        "event_id": "event",
        "relations": [
            {"from_node_id": "a", "to_node_id": "b", "relation_type": "SUPPORTS"}
        ],
    }
    store = graph.MemoryStore(Driver())
    store.close = Mock()
    store.ensure_schema = Mock()
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO(json.dumps(payload)))
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    embedding = Mock(side_effect=AssertionError("must not embed"))
    monkeypatch.setattr(memory, "_embed", embedding)
    assert memory.cmd_link_nodes(SimpleNamespace(input=None))["created"] == 1
    embedding.assert_not_called()
    store.close.assert_called_once()


def test_find_keeps_both_endpoints_of_incoming_links():
    driver = MagicMock()
    driver.session.return_value.__enter__.return_value.run.return_value = Result(
        [
            {
                "node": {
                    "node_id": "new",
                    "fact": "A fact",
                    graph.vector_property(GEN): [1, 0],
                },
                "score": 1,
                "sources": [],
                "relations": [
                    {
                        "relation_with": "older",
                        "relation_type": "SUPPORTS",
                        "from_node_id": "older",
                        "to_node_id": "new",
                    }
                ],
            }
        ]
    )
    row = graph.MemoryStore(driver).find([1, 0], 10, GEN)[0]
    assert row["relations"][0]["from_node_id"] == "older"
    assert row["relations"][0]["to_node_id"] == "new"
    query = driver.session.return_value.__enter__.return_value.run.call_args.args[0]
    assert "(node)-[r]-(other:Memory)" in query


def test_export_keeps_link_replay_markers(tmp_path):
    driver = MagicMock()
    tx = Mock()
    tx.run.side_effect = lambda query, **kwargs: (
        Result([{"item": {"event_id": "later-event"}}])
        if "LinkEvent" in query
        else Result()
    )
    driver.session.return_value.__enter__.return_value.execute_read.side_effect = (
        lambda callback: callback(tx)
    )
    destination = tmp_path / "export.json"
    tx.run.side_effect = lambda query, **kwargs: (
        Result([{"item": {"node_id": "old", "fact": "Old fact."}}])
        if "properties(n) AS item" in query
        else Result([{"item": {"event_id": "later-event"}}])
        if "LinkEvent" in query
        else Result()
    )
    graph.MemoryStore(driver).export(str(destination))
    exported = json.loads(destination.read_text())
    assert exported["link_markers"] == [{"event_id": "later-event"}]
    assert exported["nodes"] == [
        {"node_id": "old", "fact": "Old fact.", "fact_date": ""}
    ]


# Fact reuse checks use generated records only; they do not prove live Neo4j behavior.
def fact_values(fact=FACT):
    return graph.asdict(fact)


def memory_creates(driver):
    return [
        params["values"]
        for query, params in driver.committed
        if "CREATE (n:Memory)" in query
    ]


def test_same_batch_fact_reuses_node_and_source():
    driver = Driver()
    other = copy.copy(FACT)
    other.fact_key = "f2"
    other.fact = "  The project  uses a graph.  "
    result = graph.MemoryStore(driver).save_nodes(
        [FACT, other], [], SOURCE, "e", {"f1": [1, 0], "f2": [0, 1]}, PROFILE
    )
    assert result["fact_ids"]["f1"] == result["fact_ids"]["f2"]
    assert (result["created"], result["reused"]) == (1, 1)
    assert len(memory_creates(driver)) == 1
    assert sum("CREATE (s:SourceRef)" in q for q, _ in driver.committed) == 1


def test_later_event_reuses_node_and_adds_source_without_replacing_values():
    first = Driver()
    original = save(first)
    record = memory_creates(first)[0]
    second = Driver(dedup_nodes={record["dedup_key"]: record["node_id"]})
    changed_confidence = copy.copy(FACT)
    changed_confidence.confidence = 0.25
    result = graph.MemoryStore(second).save_nodes(
        [changed_confidence], [], SOURCE, "later", {"f1": [0, 1]}, PROFILE
    )
    assert result["fact_ids"] == original["fact_ids"]
    assert (result["created"], result["reused"]) == (0, 1)
    assert memory_creates(second) == []
    assert sum("CREATE (s:SourceRef)" in q for q, _ in second.committed) == 1
    assert not any("SET n" in q for q, _ in second.committed)


@pytest.mark.parametrize("field", ["fact"])
def test_changed_fact_detail_has_distinct_identity(field):
    values = fact_values()
    changed = dict(values, **{field: "different"})
    assert graph._fact_identity(values) != graph._fact_identity(changed)


def test_identity_normalizes_unicode_spacing_and_missing_what_only():
    assert graph._fact_identity({"fact": "  Café  plan "}) == graph._fact_identity(
        {
            "fact": "Café plan",
            "what": "Café plan",
            "confidence": 0.2,
            "fact_key": "other",
        }
    )
    assert graph._fact_identity({"fact": "US"}) != graph._fact_identity({"fact": "us"})
    assert graph._fact_identity({"fact": "Works?"}) != graph._fact_identity(
        {"fact": "Works!"}
    )


def test_fact_reuse_skips_self_update_without_superseding_node():
    driver = Driver(dedup_nodes={graph._fact_identity(fact_values()): "older"})
    result = save(driver, [graph.RelationInput("f1", "older", "UPDATES")])
    assert result["skipped_self_links"] == 1
    assert not any("CREATE (a)-[r:" in q for q, _ in driver.committed)


def test_collapsed_fact_keys_reuse_same_relation():
    driver = Driver()
    other = copy.copy(FACT)
    other.fact_key = "f2"
    result = graph.MemoryStore(driver).save_nodes(
        [FACT, other],
        [graph.RelationInput(key, "older", "SUPPORTS") for key in ("f1", "f2")],
        SOURCE,
        "e",
        {"f1": [1, 0], "f2": [1, 0]},
        PROFILE,
    )
    assert result["created"] == 1
    assert sum("CREATE (a)-[r:" in q for q, _ in driver.committed) == 1


def test_collapsed_reverse_relation_rolls_back():
    other = copy.copy(FACT)
    other.fact_key = "f2"
    driver = Driver()
    with pytest.raises(common.MemoryError, match="reverse link"):
        graph.MemoryStore(driver).save_nodes(
            [FACT, other],
            [
                graph.RelationInput("f1", "older", "SUPPORTS"),
                graph.RelationInput(
                    to_fact_key="f2", relation_with="older", relation_type="SUPPORTS"
                ),
            ],
            SOURCE,
            "e",
            {"f1": [1, 0], "f2": [1, 0]},
            PROFILE,
        )
    assert driver.committed == []


def test_active_fact_queries_and_unique_constraint():
    driver = Driver()
    store = graph.MemoryStore(driver)
    store.ensure_schema()
    assert any(
        "Memory" in q and "n.dedup_key IS UNIQUE" in q for q, _ in driver.outside
    )
    save(driver, [graph.RelationInput("f1", "older", "UPDATES")])
    lookups = [
        q
        for q, _ in driver.committed
        if "dedup_key" in q and q.startswith("MATCH (n:Memory)")
    ]
    assert all("n.status = 'active'" in q for q in lookups)
    assert any("REMOVE b.dedup_key" in q for q, _ in driver.committed)


@pytest.mark.parametrize("reuse", [False, True])
@pytest.mark.parametrize("with_relation", [False, True])
def test_every_capture_write_failure_rolls_back(reuse, with_relation):
    kwargs = (
        {"dedup_nodes": {graph._fact_identity(fact_values()): "same"}} if reuse else {}
    )
    relations = [graph.RelationInput("f1", "older", "UPDATES")] if with_relation else []
    completed = Driver(**kwargs)
    save(completed, relations)
    for step in range(1, len(completed.committed) + 1):
        driver = Driver(fail_at=step, **kwargs)
        with pytest.raises(RuntimeError, match="injected failure"):
            save(driver, relations)
        assert driver.committed == []


@pytest.mark.parametrize(
    "exc,code",
    [
        (FileNotFoundError("PRIVATE path"), "file_not_found"),
        (PermissionError("PRIVATE path"), "permission_denied"),
        (FileExistsError("PRIVATE path"), "destination_exists"),
        (TimeoutError("PRIVATE address"), "operation_timeout"),
        (ConnectionError("PRIVATE address"), "connection_failed"),
        (OSError("PRIVATE disk"), "file_or_system_error"),
        (RuntimeError("PRIVATE unknown"), "operation_failed"),
        (UnicodeDecodeError("utf8", b"PRIVATE", 0, 1, "PRIVATE"), "invalid_encoding"),
    ],
)
def test_safe_failure_categories(exc, code):
    result = common.error_result(exc, "link_nodes")
    assert result["code"] == code
    assert result["operation"] == "link_nodes"
    assert "same event ID" in result["next_step"]
    assert "PRIVATE" not in json.dumps(result)


def test_json_error_has_location_without_input(monkeypatch, capsys):
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO('{"PRIVATE":'))
    assert memory.main(["save_nodes"]) == 1
    result = json.loads(capsys.readouterr().err)
    assert result["code"] == "invalid_json"
    assert "line 1" in result["error"]
    assert "PRIVATE" not in json.dumps(result)


@pytest.mark.parametrize(
    "argv",
    [[], ["PRIVATE"], ["find"], ["find", "--query", "PRIVATE", "--limit", "PRIVATE"]],
)
def test_invalid_cli_arguments_are_safe_json(argv, capsys):
    assert memory.main(argv) == 1
    result = json.loads(capsys.readouterr().err)
    assert result["code"] == "invalid_arguments"
    assert "PRIVATE" not in json.dumps(result)


@pytest.mark.parametrize(
    "command,payload",
    [
        ("save_nodes", {"facts": None}),
        ("save_nodes", {"facts": ["PRIVATE"]}),
        ("save_nodes", {"facts": [{"fact": "PRIVATE"}]}),
        (
            "save_nodes",
            {"facts": [{"fact_key": "f", "fact": "valid", "PRIVATE": "private"}]},
        ),
        ("save_nodes", {"source": []}),
        ("save_nodes", {"relations": {}}),
        ("correct", {"node_id": "known", "facts": None}),
        ("correct", {"node_id": "known", "facts": [{}]}),
        ("link_nodes", {"relations": None}),
        ("link_nodes", {"relations": [{}]}),
    ],
)
def test_bad_payload_shapes_report_input_error_before_driver(
    command, payload, monkeypatch, capsys
):
    monkeypatch.setattr(memory.sys, "stdin", io.StringIO(json.dumps(payload)))
    driver = Mock(side_effect=AssertionError("must not connect"))
    monkeypatch.setattr(memory, "_driver", driver)
    assert memory.main([command]) == 1
    result = json.loads(capsys.readouterr().err)
    assert result["code"] == "invalid_input"
    assert result["operation"] == command
    assert "PRIVATE" not in json.dumps(result)
    driver.assert_not_called()


@pytest.mark.parametrize(
    "db_code,expected",
    [
        ("Neo.ClientError.Security.Unauthorized", "database_access_denied"),
        (
            "Neo.ClientError.Schema.ConstraintValidationFailed",
            "database_constraint_failed",
        ),
        ("Neo.ClientError.Statement.SyntaxError", "database_query_failed"),
        ("Neo.TransientError.Transaction.DeadlockDetected", "database_busy"),
        ("Neo.DatabaseError.General.UnknownError", "database_failed"),
    ],
)
def test_real_driver_error_types_have_safe_codes(db_code, expected):
    from neo4j.exceptions import Neo4jError

    with pytest.warns(DeprecationWarning):
        exc = Neo4jError.hydrate(message="PRIVATE query and password", code=db_code)
    result = common.error_result(exc, "link_nodes")
    assert result["code"] == expected
    assert "PRIVATE" not in json.dumps(result)


@pytest.mark.parametrize("kind", ["ServiceUnavailable", "SessionExpired"])
def test_real_driver_connection_failures_are_distinct(kind):
    import neo4j.exceptions

    exc = getattr(neo4j.exceptions, kind)("PRIVATE")
    result = common.error_result(exc, "status")
    assert result["code"] == "database_unavailable"
    assert "PRIVATE" not in json.dumps(result)


@pytest.mark.parametrize(
    "status,code",
    [
        (301, "embedding_redirect_refused"),
        (401, "embedding_access_denied"),
        (403, "embedding_access_denied"),
        (404, "embedding_not_found"),
        (429, "embedding_rate_limited"),
        (500, "embedding_http_error"),
    ],
)
def test_embedding_http_errors_identify_status_without_body(monkeypatch, status, code):
    connection = Mock()
    response = connection.getresponse.return_value
    response.status = status
    response.read.return_value = b"PRIVATE service response"
    monkeypatch.setattr(embedding, "_addresses", lambda *a: ["127.0.0.1"])
    monkeypatch.setattr(
        embedding.socket, "create_connection", Mock(return_value=Mock())
    )
    monkeypatch.setattr(
        embedding.http.client, "HTTPConnection", Mock(return_value=connection)
    )
    with pytest.raises(embedding.EmbeddingError) as caught:
        embedding.embed(
            ["PRIVATE fact"], "http://localhost/v1", "test", api_key="PRIVATE"
        )
    result = common.error_result(caught.value, "save_nodes", safe=True)
    assert result["code"] == code
    assert f"HTTP {status}" in result["error"]
    assert "PRIVATE" not in json.dumps(result)
    response.read.assert_not_called()
    connection.close.assert_called_once()


@pytest.mark.parametrize(
    "exc,code",
    [
        (TimeoutError("PRIVATE"), "embedding_timeout"),
        (ConnectionRefusedError("PRIVATE"), "embedding_unavailable"),
    ],
)
def test_embedding_connection_failure_codes(monkeypatch, exc, code):
    monkeypatch.setattr(embedding, "_addresses", lambda *a: ["127.0.0.1"])
    monkeypatch.setattr(embedding.socket, "create_connection", Mock(side_effect=exc))
    with pytest.raises(embedding.EmbeddingError) as caught:
        embedding.embed(["PRIVATE fact"], "http://localhost/v1", "test")
    assert str(caught.value).startswith(code + ":")
    assert "PRIVATE" not in str(caught.value)


def test_setup_retains_safe_plan_failure(monkeypatch, capsys):
    monkeypatch.setattr(
        setup,
        "plan_setup",
        Mock(
            side_effect=common.MemoryError(
                "plan_changed: show and approve a new plan; no changes made."
            )
        ),
    )
    assert setup.main(["plan"]) == 1
    result = json.loads(capsys.readouterr().out)
    assert result["status"] == "blocked"
    assert result["code"] == "plan_changed"
    assert result["operation"] == "plan"


def test_setup_invalid_arguments_do_not_echo_input(capsys):
    assert setup.main(["apply", "PRIVATE"]) == 1
    result = json.loads(capsys.readouterr().out)
    assert result["code"] == "invalid_arguments"
    assert "PRIVATE" not in json.dumps(result)


def test_process_failure_details_stay_private():
    import subprocess

    for exc, code in [
        (
            subprocess.CalledProcessError(
                1, ["PRIVATE"], output="PRIVATE", stderr="PRIVATE"
            ),
            "program_failed",
        ),
        (
            subprocess.TimeoutExpired(["PRIVATE"], 10, output="PRIVATE"),
            "operation_timeout",
        ),
    ]:
        result = common.error_result(exc, "apply")
        assert result["code"] == code
        assert "PRIVATE" not in json.dumps(result)
        assert "recovery plan" in result["next_step"]


def test_missing_payload_file_reports_action_without_path(capsys):
    assert (
        memory.main(["link_nodes", "--input", "/PRIVATE-missing-file-20261212.json"])
        == 1
    )
    result = json.loads(capsys.readouterr().err)
    assert result["code"] == "file_not_found"
    assert "PRIVATE" not in json.dumps(result)


def test_help_still_exits_successfully(capsys):
    with pytest.raises(SystemExit) as caught:
        memory.main(["--help"])
    assert caught.value.code == 0
    assert "usage:" in capsys.readouterr().out


def test_embedding_error_reaches_command_output(monkeypatch, capsys):
    def fail(args):
        raise embedding.EmbeddingError(
            "embedding_access_denied: check the saved API key. HTTP 401."
        )

    parser = Mock()
    parser.parse_args.return_value = SimpleNamespace(func=fail, command="find")
    monkeypatch.setattr(memory, "build_parser", lambda: parser)
    assert memory.main(["find"]) == 1
    result = json.loads(capsys.readouterr().err)
    assert result["code"] == "embedding_access_denied"
    assert result["operation"] == "find"
    assert "API key" in result["next_step"]


@pytest.mark.parametrize(
    "code",
    [
        "storage_unavailable",
        "credential_missing",
        "existing_credential",
        "database_unavailable",
    ],
)
def test_setup_parent_uses_only_allowlisted_worker_code(monkeypatch, code):
    import subprocess

    monkeypatch.setattr(setup.shutil, "which", lambda _: "/uv")
    output = (
        b"PRIVATE log\n"
        + json.dumps({"code": code, "error": "PRIVATE password"}).encode()
    )
    monkeypatch.setattr(
        setup,
        "_run",
        Mock(side_effect=subprocess.CalledProcessError(1, ["PRIVATE"], stderr=output)),
    )
    with pytest.raises(common.MemoryError) as caught:
        setup._runtime(Path("/worker/python"), "check-keyring")
    result = common.error_result(caught.value, "apply", safe=True)
    assert result["code"] == code
    assert "PRIVATE" not in json.dumps(result)


@pytest.mark.parametrize(
    "output",
    [b"PRIVATE not json", b'{"code":"PRIVATE"}', b"[]", b'{"code":["PRIVATE"]}', b""],
)
def test_setup_parent_rejects_unknown_worker_output(monkeypatch, output):
    import subprocess

    monkeypatch.setattr(setup.shutil, "which", lambda _: "/uv")
    monkeypatch.setattr(
        setup,
        "_run",
        Mock(side_effect=subprocess.CalledProcessError(1, ["PRIVATE"], stderr=output)),
    )
    with pytest.raises(subprocess.CalledProcessError) as caught:
        setup._runtime(Path("/worker/python"), "check-keyring")
    result = common.error_result(caught.value, "apply")
    assert result["code"] == "program_failed"
    assert "PRIVATE" not in json.dumps(result)


def test_setup_worker_reports_native_keyring_failure(monkeypatch, capsys):
    monkeypatch.setattr(worker.sys, "stdin", io.StringIO('{"password":"PRIVATE"}'))
    monkeypatch.setattr(
        worker,
        "native_keyring",
        Mock(
            side_effect=common.MemoryError(
                "storage_unavailable: cannot access the native credential store."
            )
        ),
    )
    assert worker.main(["check-keyring"]) == 1
    result = json.loads(capsys.readouterr().err)
    assert result["code"] == "storage_unavailable"
    assert result["operation"] == "check-keyring"
    assert "PRIVATE" not in json.dumps(result)


@pytest.mark.parametrize(
    "argv,text,code",
    [
        ([], "{}", "invalid_arguments"),
        (["PRIVATE"], "{}", "invalid_arguments"),
        (["check-keyring"], "PRIVATE", "invalid_json"),
        (["check-keyring"], "[]", "invalid_input"),
    ],
)
def test_setup_worker_bad_input_is_safe(argv, text, code, monkeypatch, capsys):
    monkeypatch.setattr(worker.sys, "stdin", io.StringIO(text))
    assert worker.main(argv) == 1
    result = json.loads(capsys.readouterr().err)
    assert result["code"] == code
    assert "PRIVATE" not in json.dumps(result)


@pytest.mark.parametrize("relation_type", sorted(graph.LINK_TYPES))
@pytest.mark.parametrize("count", [0, 5])
def test_remove_links_only_removes_selected_edges(relation_type, count):
    driver = Driver(removed_count=count)
    assert graph.MemoryStore(driver).remove_links(relation_type) == {
        "status": "removed",
        "removed": count,
    }
    assert len(driver.committed) == 2
    query, params = driver.committed[-1]
    assert f"[r:{relation_type}]" in query and "DELETE r" in query
    assert "DELETE n" not in query and "SET n" not in query
    assert params == {"node_ids": None} and not driver.outside


@pytest.mark.parametrize(
    "relation_type",
    ["", "UNKNOWN", "UNKNOWN] DELETE n //", None, []],
)
def test_remove_links_invalid_type_never_opens_transaction(relation_type):
    driver = Driver()
    with pytest.raises(common.MemoryError):
        graph.MemoryStore(driver).remove_links(relation_type)
    assert driver.committed == []


@pytest.mark.parametrize("fail_at", [1, 2])
def test_remove_links_failure_rolls_back(fail_at):
    driver = Driver(fail_at=fail_at)
    with pytest.raises(RuntimeError):
        graph.MemoryStore(driver).remove_links("SUPPORTS")
    assert driver.committed == []


def test_remove_links_cli_reuses_store_without_embeddings(monkeypatch, capsys):
    store = Mock()
    store.remove_links.return_value = {"status": "removed", "removed": 5}
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    embed = Mock(side_effect=AssertionError("must not embed"))
    monkeypatch.setattr(memory, "_embed", embed)
    assert memory.main(["remove_links", "--relation-type", "SUPPORTS"]) == 0
    assert json.loads(capsys.readouterr().out)["removed"] == 5
    store.remove_links.assert_called_once_with("SUPPORTS", None, None, None)
    store.close.assert_called_once()
    embed.assert_not_called()


def test_remove_links_requires_type(capsys):
    assert memory.main(["remove_links"]) == 1
    assert json.loads(capsys.readouterr().err)["code"] == "invalid_arguments"


def test_unknown_relation_inputs_are_rejected():
    with pytest.raises(common.MemoryError):
        graph.validate_capture(
            [FACT], [graph.RelationInput("f1", "older", "UNKNOWN")], SOURCE, "e"
        )
    with pytest.raises(common.MemoryError):
        graph.validate_existing_relations(
            [graph.ExistingRelationInput("a", "b", "UNKNOWN")], "test", "e"
        )


@pytest.mark.parametrize("node_ids", [["a", "b"], ["a", "b", "c"]])
def test_remove_links_limits_both_endpoints_to_selected_nodes(node_ids):
    driver = Driver(removed_count=2)
    assert graph.MemoryStore(driver).remove_links("SUPPORTS", node_ids)["removed"] == 2
    query, params = driver.committed[-1]
    assert "a.node_id IN $node_ids AND b.node_id IN $node_ids" in query
    assert params == {"node_ids": node_ids}
    assert "SET" not in query and "DELETE r" in query


@pytest.mark.parametrize(
    "node_ids", [[], ["a"], ["a", "a"], "a,b", ["a", ""], ["a", None], ["a", []]]
)
def test_remove_links_bad_node_selection_never_broadens_to_all(node_ids):
    driver = Driver()
    with pytest.raises(common.MemoryError):
        graph.MemoryStore(driver).remove_links("SUPPORTS", node_ids)
    assert driver.committed == []


def test_remove_links_cli_forwards_selected_nodes(monkeypatch, capsys):
    store = Mock()
    store.remove_links.return_value = {"status": "removed", "removed": 1}
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    assert (
        memory.main(
            [
                "remove_links",
                "--relation-type",
                "EXTENDS",
                "--node-id",
                "a",
                "--node-id",
                "b",
            ]
        )
        == 0
    )
    store.remove_links.assert_called_once_with("EXTENDS", ["a", "b"], None, None)
    assert json.loads(capsys.readouterr().out)["removed"] == 1


@pytest.mark.parametrize("endpoint", ["incoming", "outgoing"])
def test_endpoint_selection_anchors_one_end_only(endpoint):
    driver = Driver(removed_count=3)
    result = graph.MemoryStore(driver).remove_links(
        "EXTENDS", endpoint=endpoint, anchors=["profile"]
    )
    assert result == {"status": "removed", "removed": 3}
    query, params = driver.committed[-1]
    assert "DELETE r" in query and "SET" not in query and "DELETE n" not in query
    assert params["anchor_ids"] == ["profile"]
    if endpoint == "outgoing":
        assert "a.node_id IN $anchor_ids" in query
    else:
        assert "b.node_id IN $anchor_ids" in query


def test_endpoint_selection_does_not_constrain_the_far_end():
    driver = Driver(removed_count=2)
    graph.MemoryStore(driver).remove_links(
        "EXTENDS", endpoint="incoming", anchors=["profile"]
    )
    query, params = driver.committed[-1]
    # The far end must not be forced into a node list, otherwise the child's
    # other links would be deleted along with the profile link.
    assert "a.node_id IN $node_ids" in query
    assert params["node_ids"] is None


@pytest.mark.parametrize(
    "anchors", [[], "profile", ["", "a"], ["a", "a"], [["a"]]], ids=str
)
def test_endpoint_without_usable_anchor_never_broadens_to_all(anchors):
    driver = Driver()
    with pytest.raises(common.MemoryError):
        graph.MemoryStore(driver).remove_links("EXTENDS", anchors=anchors)
    assert driver.committed == []


def test_anchors_without_endpoint_still_selects_by_both_endpoints():
    driver = Driver(removed_count=2)
    graph.MemoryStore(driver).remove_links("EXTENDS", ["a", "b"], None, ["a"])
    query, params = driver.committed[-1]
    assert "a.node_id IN $anchor_ids" not in query
    assert "a.node_id IN $node_ids AND b.node_id IN $node_ids" in query


@pytest.mark.parametrize("endpoint", ["", "INCOMING", "both", 1, ["incoming"]])
def test_invalid_endpoint_is_rejected(endpoint):
    driver = Driver()
    with pytest.raises(common.MemoryError):
        graph.MemoryStore(driver).remove_links(
            "EXTENDS", endpoint=endpoint, anchors=["a"]
        )
    assert driver.committed == []


def test_endpoint_still_rejects_bad_relation_type():
    driver = Driver()
    with pytest.raises(common.MemoryError):
        graph.MemoryStore(driver).remove_links("UNKNOWN", anchors=["a"])
    assert driver.committed == []


def test_endpoint_can_narrow_within_anchors(monkeypatch):
    driver = Driver(removed_count=1)
    graph.MemoryStore(driver).remove_links(
        "EXTENDS", ["a", "profile"], "outgoing", anchors=["a"]
    )
    query, params = driver.committed[-1]
    assert "a.node_id IN $anchor_ids" in query
    assert "b.node_id IN $node_ids" in query
    assert params["node_ids"] == ["a", "profile"]


def test_endpoint_cli_forwards_anchors(monkeypatch, capsys):
    store = Mock()
    store.remove_links.return_value = {"status": "removed", "removed": 4}
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    assert (
        memory.main(
            [
                "remove_links",
                "--relation-type",
                "EXTENDS",
                "--endpoint",
                "incoming",
                "--anchor",
                "profile",
            ]
        )
        == 0
    )
    store.remove_links.assert_called_once_with(
        "EXTENDS", None, "incoming", ["profile"]
    )
    assert json.loads(capsys.readouterr().out)["removed"] == 4


def test_status_reports_old_fact_template_needs_rebuild(monkeypatch):
    store = Mock()
    store.profile.return_value = {**PROFILE, "template_version": 1}
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    monkeypatch.setattr(memory, "load_config", dict)
    result = memory.cmd_status(SimpleNamespace())
    assert result["pending_rebuild"] is True
    store.close.assert_called_once()


def test_reembed_stages_current_template_and_preserves_old_config(monkeypatch):
    old = {**PROFILE, "template_version": 1}
    store = Mock()
    store.snapshot.return_value = (
        0,
        [{"node_id": "old", "fact": "One fact", "who": "Mayank"}],
    )
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    monkeypatch.setattr(memory, "load_config", lambda: {"embedding": old})
    embed = Mock(return_value=[[1, 0]])
    monkeypatch.setattr(memory, "_embed", embed)
    result = memory.cmd_reembed(SimpleNamespace(base_url=None, model=None))
    assert result["status"] == "switched"
    new_profile = store.replace_vectors.call_args.args[-1]
    assert new_profile["template_version"] == embedding.TEMPLATE_VERSION == 2
    assert new_profile["generation"] != old["generation"]
    assert old["template_version"] == 1
    assert embed.call_args.args[0] == ["One fact"]
    store.close.assert_called_once()


# graph_health checks use generated fixtures only; they do not prove live Neo4j behavior.
def health_driver(nodes, edges):
    """Build a fake driver whose read transaction returns the given graph."""
    driver = MagicMock()
    tx = Mock()

    def run(query, **kwargs):
        if "properties(n) AS node" in query and "type(r) IN" not in query:
            return Result([{"node": {"node_id": n, "fact": f"Fact {n}."}} for n in nodes])
        if "AS link" in query:
            return Result(
                [{"link": {"from_node": f, "to_node": t, "type": "EXTENDS"}} for f, t in edges]
            )
        return Result()

    tx.run.side_effect = run
    driver.session.return_value.__enter__.return_value.execute_read.side_effect = (
        lambda callback: callback(tx)
    )
    return driver


def test_graph_health_counts_nodes_links_and_components():
    driver = health_driver(["p", "a", "b"], [("p", "a"), ("a", "b")])
    report = graph.MemoryStore(driver).graph_health("p")
    assert report["nodes"] == 3
    assert report["links"] == 2
    assert report["min_links_for_connectivity"] == 2
    assert report["components"] == 1
    assert report["isolated_nodes"] == []


def test_graph_health_reports_isolated_nodes():
    driver = health_driver(["p", "a", "lonely"], [("p", "a")])
    report = graph.MemoryStore(driver).graph_health("p")
    assert report["isolated_nodes"] == ["lonely"]
    assert report["violations"]["isolated_nodes"] == 1


def test_graph_health_separates_directed_from_undirected_reachability():
    # p -> a, and c -> b. Undirected, the two pairs are separate components.
    # Reversed link direction must not count as a path from the profile.
    driver = health_driver(["p", "a", "c", "b"], [("p", "a"), ("c", "b")])
    report = graph.MemoryStore(driver).graph_health("p")
    assert report["reachable_from_profile"] == 1
    assert report["components"] == 2
    assert set(report["unreachable_from_profile"]) == {"c", "b"}


def test_graph_health_flags_an_isolated_profile():
    # A profile with no links at all is a violation, not a healthy graph.
    driver = health_driver(["p", "a", "b"], [("a", "b")])
    report = graph.MemoryStore(driver).graph_health("p")
    assert report["profile_isolated"] is True
    assert report["violations"]["profile_isolated"] is True
    assert report["reachable_from_profile"] == 0


def test_graph_health_flags_profile_with_no_outgoing_links():
    # The failure mode that disconnected the live graph: children point at the
    # profile but the profile points at nothing, so nothing is reachable.
    driver = health_driver(["p", "a", "b"], [("a", "p"), ("b", "p")])
    report = graph.MemoryStore(driver).graph_health("p")
    assert report["profile_has_incoming"] is True
    assert report["profile_has_outgoing"] is False
    assert report["reachable_from_profile"] == 0


def test_graph_health_handles_missing_profile_id():
    driver = health_driver(["a", "b"], [("a", "b")])
    report = graph.MemoryStore(driver).graph_health("not-a-node")
    assert report["profile_found"] is False
    assert report["violations"]["profile_missing"] is True


def test_graph_health_ignores_links_to_deleted_nodes():
    driver = health_driver(["p", "a"], [("p", "a")])
    # Every live node is returned by the fixture, so no edge is dropped here.
    report = graph.MemoryStore(driver).graph_health("p")
    assert report["links"] == 1


def test_graph_health_is_read_only():
    driver = health_driver(["p", "a"], [("p", "a")])
    session = driver.session.return_value.__enter__.return_value
    graph.MemoryStore(driver).graph_health("p")
    session.execute_write.assert_not_called()


def test_graph_health_cli_forwards_profile_id(monkeypatch, capsys):
    store = Mock()
    store.graph_health.return_value = {"status": "ok", "nodes": 2}
    monkeypatch.setattr(memory, "_driver", Mock())
    monkeypatch.setattr(memory, "MemoryStore", lambda driver: store)
    assert memory.main(["graph_health", "--profile-id", "profile"]) == 0
    store.graph_health.assert_called_once_with("profile")
    assert json.loads(capsys.readouterr().out)["nodes"] == 2
