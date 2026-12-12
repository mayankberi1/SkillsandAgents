# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Read-only setup plans and confirmed apply. No third-party imports."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import urllib.request
import zipfile
from pathlib import Path

from memory_common import (
    CommandParser,
    MemoryError,
    error_result,
    hidden_input,
    host_dirs,
    private_dir,
)

NEO4J_VERSION = "5.26.13"
SetupError = MemoryError


def _json_url(url: str):
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.loads(response.read(2_000_000))


def _checksum(url: str) -> str:
    with urllib.request.urlopen(url + ".sha256", timeout=30) as response:
        digest = response.read(1024).decode().split()[0].lower()
    if not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise SetupError("invalid_download: no valid official checksum.")
    return digest


def script_packages() -> list[str]:
    text = Path(__file__).with_name("memory.py").read_text(encoding="utf-8")
    block = text.split("# /// script\n", 1)[1].split("# ///", 1)[0]
    metadata = tomllib.loads(
        "\n".join(line.removeprefix("# ") for line in block.splitlines())
    )
    return metadata["dependencies"]


def _port_busy(port: int) -> bool:
    with socket.socket() as connection:
        return connection.connect_ex(("127.0.0.1", port)) == 0


def _java_version(java: str | None) -> str:
    if not java:
        return ""
    result = subprocess.run(
        [java, "-version"], check=False, capture_output=True, text=True, timeout=15
    )
    return hashlib.sha256((result.stdout + result.stderr).encode()).hexdigest()


def detect_host() -> dict:
    system = platform.system()
    config, data = host_dirs()
    cpu = platform.machine().lower()
    if cpu not in {"x86_64", "amd64", "arm64", "aarch64"}:
        raise SetupError("unsupported_cpu: use x64 or arm64.")
    if system == "Linux":
        info = platform.freedesktop_os_release()
        supported = {
            "ubuntu": {"22.04", "24.04", "26.04"},
            "debian": {"11", "12", "13"},
            "rhel": {"8", "9", "10"},
        }
        version = info.get("VERSION_ID", "")
        if version not in supported.get(info.get("ID"), set()):
            raise SetupError(
                "unsupported_host: this Linux release is not in the checked support list."
            )
    elif system == "Darwin":
        version = platform.mac_ver()[0]
        if version.split(".")[0] not in {"13", "14", "15", "26"}:
            raise SetupError("unsupported_host: this macOS release is not supported.")
    elif system == "Windows":
        version = platform.release()
        if version not in {"10", "11"} or cpu not in {"x86_64", "amd64"}:
            raise SetupError("unsupported_host: use a supported x64 Windows release.")
    else:
        raise SetupError("unsupported_os: use Windows, macOS, or Linux.")
    java = shutil.which("java")
    root = data / "neo4j"
    return {
        "os": system,
        "version": version,
        "cpu": cpu,
        "python": sys.executable,
        "uv": shutil.which("uv"),
        "java": java,
        "java_version": _java_version(java),
        "config_dir": str(config),
        "data_dir": str(data),
        "existing_install": root.exists()
        or (data / "venv").exists()
        or (data / "java").exists(),
        "neo4j_on_path": shutil.which("neo4j"),
        "bolt_in_use": _port_busy(7687),
        "http_in_use": _port_busy(7474),
        "user": os.environ.get("USERNAME") if system == "Windows" else os.getuid(),
    }


def _java_artifact(host: dict) -> dict:
    os_name = {"Linux": "linux", "Darwin": "mac", "Windows": "windows"}[host["os"]]
    architecture = "aarch64" if host["cpu"] in {"arm64", "aarch64"} else "x64"
    url = (
        "https://api.adoptium.net/v3/assets/latest/21/hotspot?"
        f"architecture={architecture}&image_type=jdk&os={os_name}&vendor=eclipse"
    )
    rows = _json_url(url)
    package = rows[0]["binary"]["package"]
    return {
        "url": package["link"],
        "sha256": package["checksum"],
        "kind": "java",
        "version": rows[0]["version"]["semver"],
        "source": url,
    }


def plan_setup() -> dict:
    host = detect_host()
    suffix = "windows.zip" if host["os"] == "Windows" else "unix.tar.gz"
    url = f"https://dist.neo4j.org/neo4j-community-{NEO4J_VERSION}-{suffix}"
    artifacts = [
        {
            "kind": "neo4j",
            "version": NEO4J_VERSION,
            "url": url,
            "sha256": _checksum(url),
        }
    ]
    # Use one private JDK 21 on each OS. No system Java changes or version ambiguity.
    artifacts.append(_java_artifact(host))
    blocked = []
    if (
        host["existing_install"]
        or host["neo4j_on_path"]
        or host["bolt_in_use"]
        or host["http_in_use"]
    ):
        blocked.append(
            "existing_install: setup will not replace an install or use occupied ports."
        )
    if not host["uv"]:
        blocked.append("uv_missing: install uv before running the skill.")
    if host["os"] == "Windows":
        import ctypes

        if not ctypes.windll.shell32.IsUserAnAdmin():
            blocked.append(
                "permission_required: use the same user's elevated terminal for service setup."
            )
    elif host["user"] == 0:
        blocked.append("wrong_user: run as the desktop user, not root.")
    plan = {
        "host": host,
        "artifacts": artifacts,
        "packages": script_packages(),
        "script_hashes": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(Path(__file__).parent.glob("*.py"))
        },
        "blocked_reasons": blocked,
        "actions": [
            f"Create private folders under {host['data_dir']} and {host['config_dir']}.",
            "Download and verify the listed Neo4j and JDK archives; keep JDK private to Memory.",
            "Create a uv environment with the listed packages; check the native keyring as this OS user.",
            "Bind Bolt to 127.0.0.1:7687; disable HTTP and HTTPS.",
            "Start Neo4j as the current desktop user on Linux/macOS; on Windows use LocalService with read/execute access to program/JDK files and Modify access only to data, logs, and run folders.",
            "Use a hidden password prompt; save it in the native store; change the initial password over loopback Bolt using query parameters.",
            "Create constraints, verify authentication, and stop the service on setup failure.",
        ],
    }
    canonical = json.dumps(plan, sort_keys=True).encode()
    plan["digest"] = hashlib.sha256(canonical).hexdigest()
    plan["plan_id"] = plan["digest"][:16]
    return plan


def _archive(artifact: dict, destination: Path) -> None:
    if destination.exists():
        raise SetupError("existing_install: refusing to replace an install folder.")
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary)
        archive = folder / (
            "download.zip" if artifact["url"].endswith(".zip") else "download.tar.gz"
        )
        with (
            urllib.request.urlopen(artifact["url"], timeout=60) as source,
            archive.open("wb") as target,
        ):
            shutil.copyfileobj(source, target)
        with archive.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != artifact["sha256"]:
                raise SetupError(
                    "invalid_download: archive checksum does not match the approved plan."
                )
        extracted = folder / "extracted"
        extracted.mkdir()
        if archive.suffix == ".zip":
            with zipfile.ZipFile(archive) as zf:
                if any(
                    ".." in Path(name).parts or Path(name).is_absolute() or ":" in name
                    for name in zf.namelist()
                ):
                    raise SetupError("invalid_download: unsafe archive path.")
                zf.extractall(extracted)
        else:
            with tarfile.open(archive) as tf:
                tf.extractall(extracted, filter="data")
        roots = list(extracted.iterdir())
        if len(roots) != 1 or not roots[0].is_dir():
            raise SetupError("invalid_download: expected one archive folder.")
        shutil.move(str(roots[0]), destination)


def _run(command: list[str], **kwargs):
    return subprocess.run(command, check=True, capture_output=True, **kwargs)


def _runtime(python: Path, command: str, password: str | None = None) -> None:
    uv = shutil.which("uv")
    if not uv:
        raise SetupError("uv_missing: no setup worker can run.")
    try:
        _run(
            [
                uv,
                "run",
                "--offline",
                "--no-project",
                "--python",
                str(python),
                "--no-sync",
                "-m",
                "setup_runtime",
                command,
            ],
            cwd=Path(__file__).parent,
            input=json.dumps({"password": password}).encode(),
            timeout=150,
        )
    except subprocess.CalledProcessError as exc:
        try:
            code = json.loads(exc.stderr.splitlines()[-1]).get("code")
        except (AttributeError, IndexError, ValueError):
            raise exc from None
        if isinstance(code, str) and code in {
            "storage_unavailable",
            "credential_missing",
            "existing_credential",
            "database_access_denied",
            "database_unavailable",
            "database_query_failed",
            "database_constraint_failed",
            "database_busy",
            "database_failed",
        }:
            raise SetupError(
                f"{code}: the setup worker could not finish this step."
            ) from exc
        raise


def _service(plan: dict, action: str, env: dict) -> None:
    if action not in {"windows-service install", "start", "stop"}:
        raise SetupError("invalid_action: the service action is not allowed.")
    home = Path(plan["host"]["data_dir"]) / "neo4j"
    if plan["host"]["os"] == "Windows":
        # Only the allowed literal action enters command text; paths stay in the environment.
        powershell = str(
            Path(os.environ["SystemRoot"])
            / "System32/WindowsPowerShell/v1.0/powershell.exe"
        )
        script = (
            "$p=$env:NEO4J_HOME+'\\bin\\neo4j.bat'; & $p "
            + action
            + "; exit $LASTEXITCODE"
        )
        _run(
            [
                powershell,
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                script,
            ],
            env=env,
            timeout=60,
        )
    else:
        _run([str(home / "bin/neo4j"), action], env=env, timeout=60)


def apply_setup(plan_id: str, approved_plan_digest: str) -> dict:
    # Rebuilding the complete read-only plan works across processes without a plan cache.
    plan = plan_setup()
    if plan["plan_id"] != plan_id or plan["digest"] != approved_plan_digest:
        raise SetupError("plan_changed: show and approve a new plan; no changes made.")
    if plan["blocked_reasons"]:
        raise SetupError(
            "setup_blocked: resolve the displayed reasons; no changes made."
        )
    password = hidden_input("Neo4j password (hidden input, at least 12 characters): ")
    if len(password) < 12 or password == "neo4j":
        raise SetupError("invalid_password: use at least 12 characters.")
    host = plan["host"]
    data = Path(host["data_dir"])
    completed = []
    env = dict(os.environ)
    started = False
    step = "create_private_folders"
    try:
        private_dir(data)
        private_dir(Path(host["config_dir"]))
        completed.append("Created private Memory folders.")
        venv = data / "venv"
        if venv.exists():
            raise SetupError(
                "existing_environment: review the prior setup before retry."
            )
        step = "create_python_environment"
        _run([host["uv"], "venv", "--python", host["python"], str(venv)], timeout=60)
        python = venv / (
            "Scripts/python.exe" if host["os"] == "Windows" else "bin/python"
        )
        step = "install_python_packages"
        _run(
            [host["uv"], "pip", "install", "--python", str(python), *plan["packages"]],
            timeout=60,
        )
        completed.append("Created the environment and installed the approved packages.")
        step = "check_native_keyring"
        _runtime(python, "check-keyring")
        step = "save_database_credential"
        _runtime(python, "store-key", password)
        completed.append(
            "Checked the native credential store and saved the database credential."
        )
        for artifact in plan["artifacts"]:
            step = "download_and_extract_" + artifact["kind"]
            _archive(artifact, data / artifact["kind"])
            completed.append("Verified and extracted " + artifact["kind"] + ".")
        java_home = data / "java"
        if host["os"] == "Darwin":
            java_home = java_home / "Contents/Home"
        env.update(NEO4J_HOME=str(data / "neo4j"), JAVA_HOME=str(java_home))
        conf = data / "neo4j/conf/neo4j.conf"
        # New install only; write the complete minimal settings rather than append duplicates.
        step = "write_database_settings"
        conf.write_text(
            "server.default_listen_address=127.0.0.1\n"
            "server.bolt.listen_address=127.0.0.1:7687\n"
            "server.http.enabled=false\nserver.https.enabled=false\n"
            "server.windows_service_name=memory-neo4j\n",
            encoding="utf-8",
        )
        if host["os"] == "Windows":
            step = "configure_windows_service"
            _service(plan, "windows-service install", env)
            system = Path(os.environ["SystemRoot"]) / "System32"
            _run(
                [
                    str(system / "sc.exe"),
                    "config",
                    "memory-neo4j",
                    "obj=",
                    "NT AUTHORITY\\LocalService",
                    "password=",
                    "",
                ]
            )
            # Program files stay read-only to the service. Only runtime folders are writable.
            _run([str(system / "icacls.exe"), str(data), "/grant", "*S-1-5-19:(RX)"])
            _run(
                [
                    str(system / "icacls.exe"),
                    str(data / "java"),
                    "/grant",
                    "*S-1-5-19:(OI)(CI)RX",
                    "/T",
                ]
            )
            _run(
                [
                    str(system / "icacls.exe"),
                    str(data / "neo4j"),
                    "/grant",
                    "*S-1-5-19:(OI)(CI)RX",
                    "/T",
                ]
            )
            for name in ("data", "logs", "run"):
                directory = data / "neo4j" / name
                directory.mkdir(exist_ok=True)
                _run(
                    [
                        str(system / "icacls.exe"),
                        str(directory),
                        "/grant",
                        "*S-1-5-19:(OI)(CI)M",
                        "/T",
                    ]
                )
        step = "start_database"
        started = True
        _service(plan, "start", env)
        completed.append("Started the loopback-only database with the planned account.")
        step = "initialize_database"
        _runtime(python, "initialize", password)
        completed.append(
            "Changed the password, created constraints, and verified the connection."
        )
        return {"status": "ok", "completed": completed}
    except Exception as exc:  # noqa: BLE001 - Install tools may return private data.
        if started:
            try:
                _service(plan, "stop", env)
                completed.append("Stopped the database after setup failed.")
            except Exception:  # noqa: BLE001 - Record failed cleanup without exposing output.
                completed.append(
                    "Could not confirm the database stopped; stop it before retry."
                )
        return {
            **error_result(exc, "apply", safe=isinstance(exc, MemoryError)),
            "status": "failed",
            "failed_step": step,
            "completed": completed,
        }


def main(argv: list[str]) -> int:
    parser = CommandParser()
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("plan")
    p = sub.add_parser("apply")
    p.add_argument("plan_id")
    p.add_argument("digest")
    operation = "setup"
    try:
        args = parser.parse_args(argv)
        operation = args.command
        result = (
            plan_setup()
            if args.command == "plan"
            else apply_setup(args.plan_id, args.digest)
        )
        print(json.dumps(result, indent=2))
        return int(result.get("status") == "failed")
    except Exception as exc:  # noqa: BLE001 - Never expose command output or credentials.
        result = error_result(exc, operation, safe=isinstance(exc, MemoryError))
        result["status"] = "blocked"
        print(json.dumps(result))
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
