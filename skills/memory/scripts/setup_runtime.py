# /// script
# requires-python = ">=3.12"
# dependencies = ["neo4j==5.27.0", "keyring==25.6.0"]
# ///
"""Private setup worker. Runs in the approved environment, never by import."""

from __future__ import annotations

import json
import sys
import time

from memory_common import BOLT_URL, MemoryError, native_keyring, read_key, write_key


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


if __name__ == "__main__":
    try:
        payload = json.loads(sys.stdin.read())
        run(sys.argv[1], payload.get("password"))
    except Exception:  # noqa: BLE001 - Child errors must never contain private values.
        print("setup_worker_failed", file=sys.stderr)
        sys.exit(1)
