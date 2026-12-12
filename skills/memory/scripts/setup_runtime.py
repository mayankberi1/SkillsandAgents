# /// script
# requires-python = ">=3.12"
# dependencies = ["neo4j==5.27.0", "keyring==25.6.0"]
# ///
"""Private setup worker. Runs in the approved environment, never by import."""

from __future__ import annotations

import json
import sys
import time

from memory_common import (
    BOLT_URL,
    MemoryError,
    error_result,
    native_keyring,
    read_key,
    write_key,
)


def run(command: str, password: str | None) -> None:
    if command == "check-keyring":
        native_keyring()
        return
    if command == "store-key":
        if read_key("neo4j", required=False):
            raise MemoryError(
                "existing_credential: review the earlier install before setup."
            )
        write_key("neo4j", password)
        return
    if command != "initialize":
        raise MemoryError("invalid_command")
    from memory_store import MemoryStore
    from neo4j import GraphDatabase
    from neo4j.exceptions import ServiceUnavailable

    # Initial credentials are usable only on this new loopback-bound install.
    for attempt in range(30):
        try:
            with (
                GraphDatabase.driver(
                    BOLT_URL, auth=("neo4j", "neo4j"), connection_timeout=2
                ) as driver,
                driver.session(database="system") as session,
            ):
                session.run(
                    "ALTER CURRENT USER SET PASSWORD FROM $old TO $new",
                    old="neo4j",
                    new=password,
                ).consume()
            break
        except ServiceUnavailable:
            if attempt == 29:
                raise
            time.sleep(1)
    with GraphDatabase.driver(BOLT_URL, auth=("neo4j", read_key("neo4j"))) as driver:
        driver.verify_connectivity()
        MemoryStore(driver).ensure_schema()


def main(argv: list[str]) -> int:
    operation = "setup_worker"
    try:
        if len(argv) != 1 or argv[0] not in {
            "check-keyring",
            "store-key",
            "initialize",
        }:
            raise MemoryError(
                "invalid_arguments: use a supported setup worker command."
            )
        operation = argv[0]
        payload = json.loads(sys.stdin.read())
        if not isinstance(payload, dict):
            raise MemoryError("invalid_input: the setup worker needs a JSON object.")
        run(operation, payload.get("password"))
        return 0
    except Exception as exc:  # noqa: BLE001 - Child errors must never contain private values.
        print(
            json.dumps(error_result(exc, operation, safe=isinstance(exc, MemoryError))),
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
