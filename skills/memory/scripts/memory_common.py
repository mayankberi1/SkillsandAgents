# /// script
# requires-python = ">=3.12"
# dependencies = ["keyring==25.6.0"]
# ///
"""Shared paths, protected files, and native credential access."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import platform
import stat
import subprocess
import tempfile
import warnings
from pathlib import Path

SERVICE_NAME = "memory-neo4j"
BOLT_URL = "bolt://127.0.0.1:7687"


class MemoryError(Exception):
    """An error that contains no input content or secret."""


class CommandParser(argparse.ArgumentParser):
    def error(self, message):
        raise MemoryError(
            "invalid_arguments: a command or option is missing or invalid; check --help."
        )


def error_result(exc: Exception, operation: str, *, safe: bool = False) -> dict:
    """Return fixed diagnostics; never return driver text, paths, or server bodies."""
    message = "operation_failed: no success confirmed; inspect the operation and retry."
    next_step = "Check the command and settings. Report the operation and error code if it fails again."
    if safe:
        message = str(exc)
    elif isinstance(exc, json.JSONDecodeError):
        message = f"invalid_json: invalid JSON at line {exc.lineno}, column {exc.colno}; check commas, quotes, and brackets."
    elif isinstance(exc, UnicodeError):
        message = "invalid_encoding: input must use UTF-8 text."
    elif isinstance(exc, FileNotFoundError):
        message = "file_not_found: a required file or program was not found."
    elif isinstance(exc, PermissionError):
        message = "permission_denied: this user cannot access a required file or run a program."
    elif isinstance(exc, FileExistsError):
        message = "destination_exists: the destination already exists; choose another destination."
    elif isinstance(exc, subprocess.TimeoutExpired):
        message = "operation_timeout: a required program did not finish in time."
    elif isinstance(exc, subprocess.CalledProcessError):
        message = "program_failed: a required program returned a failure status."
    elif isinstance(exc, TimeoutError):
        message = "operation_timeout: the operation did not respond in time."
    elif isinstance(exc, ConnectionError):
        message = "connection_failed: cannot connect to the required service."
    elif isinstance(exc, OSError):
        message = "file_or_system_error: a file or system operation failed."
    elif type(exc).__module__.startswith("neo4j."):
        from neo4j.exceptions import Neo4jError, ServiceUnavailable, SessionExpired

        if isinstance(exc, (ServiceUnavailable, SessionExpired)):
            message = "database_unavailable: cannot complete the database connection."
        elif isinstance(exc, Neo4jError):
            code = exc.code or ""
            if code.startswith("Neo.ClientError.Security."):
                message = "database_access_denied: the database rejected the saved credentials or access."
            elif code.startswith("Neo.ClientError.Schema."):
                message = "database_constraint_failed: the write conflicts with a database rule."
            elif code.startswith("Neo.ClientError.Statement."):
                message = (
                    "database_query_failed: the database rejected the skill query."
                )
            elif code.startswith("Neo.TransientError."):
                message = "database_busy: the database could not complete the transaction after retries."
            else:
                message = (
                    "database_failed: the database could not complete the operation."
                )
    code = message.partition(":")[0]
    if code == "reembed_required":
        next_step = "Run reembed with the configured model. Old vectors remain active until the new build succeeds."
    elif code.startswith("database_"):
        next_step = "Run Memory status. Check the database service and saved credentials; report query or constraint errors for repair."
    elif code.startswith("embedding_") or code in {
        "invalid_vector",
        "invalid_response",
        "invalid_endpoint",
    }:
        next_step = "Check the embedding endpoint, model, service, and saved API key. Follow rebuild instructions if the model changed."
    elif code.startswith("invalid_"):
        next_step = (
            "Check --help and the skill payload format. Correct the input and retry."
        )
    elif code in {
        "file_not_found",
        "permission_denied",
        "file_or_system_error",
        "destination_exists",
    }:
        next_step = "Check the input and destination paths, access rights, free space, and required programs."
    elif code in {"storage_unavailable", "credential_missing"}:
        next_step = "Run status in the user's desktop session. Restore native keyring access before setup or credential changes."
    if operation in {"save_nodes", "correct", "link_nodes"}:
        next_step += " No success confirmed; keep the same event ID when retrying."
    if operation in {"setup", "apply"}:
        next_step += " Check completed actions and obtain approval for a new recovery plan before further setup changes."
    return {
        "status": "error",
        "operation": operation,
        "code": code,
        "error": message,
        "next_step": next_step,
    }


def host_dirs() -> tuple[Path, Path]:
    system = platform.system()
    if system == "Windows":
        config = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming"))
        data = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
        return config / "Memory", data / "Memory"
    if system == "Darwin":
        directory = Path.home() / "Library/Application Support/Memory"
        return directory, directory
    if system == "Linux":
        config = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
        data = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share"))
        return config / "memory", data / "memory"
    raise MemoryError("unsupported_os: use Windows, macOS, or Linux.")


def _windows_acl(path: Path, *, apply: bool) -> None:
    executable = (
        Path(os.environ["SystemRoot"])
        / "System32/WindowsPowerShell/v1.0/powershell.exe"
    )
    script = (
        "$ErrorActionPreference='Stop';"
        "$p=$env:MEMORY_ACL_PATH;"
        "$sid=[System.Security.Principal.WindowsIdentity]::GetCurrent().User;"
        "$acl=Get-Acl -LiteralPath $p;"
        "if($acl.GetOwner([System.Security.Principal.SecurityIdentifier]).Value -ne $sid.Value){exit 1};"
    )
    if apply:
        script += (
            "$acl.SetAccessRuleProtection($true,$false);"
            "foreach($r in @($acl.Access)){$acl.RemoveAccessRuleSpecific($r)};"
            "$inherit=if((Get-Item -LiteralPath $p).PSIsContainer){'ContainerInherit,ObjectInherit'}else{'None'};"
            "foreach($id in @($sid.Value,'S-1-5-18')){"
            "$r=[System.Security.AccessControl.FileSystemAccessRule]::new("
            "[System.Security.Principal.SecurityIdentifier]::new($id),'FullControl',$inherit,'None','Allow');"
            "$acl.AddAccessRule($r)};Set-Acl -LiteralPath $p -AclObject $acl;"
        )
    else:
        script += (
            "foreach($r in $acl.Access){"
            "$id=$r.IdentityReference.Translate([System.Security.Principal.SecurityIdentifier]).Value;"
            "if($id -notin @($sid.Value,'S-1-5-18')){exit 1}};"
        )
    subprocess.run(
        [str(executable), "-NoProfile", "-NonInteractive", "-Command", script],
        env=dict(os.environ, MEMORY_ACL_PATH=str(path)),
        check=True,
        capture_output=True,
    )


def protect(path: Path) -> None:
    if path.is_symlink():
        raise MemoryError("unsafe_path: symbolic links are not allowed.")
    if os.name == "nt":
        _windows_acl(path, apply=True)
    else:
        if path.stat().st_uid != os.getuid():
            raise MemoryError("unsafe_path: the current user must own this path.")
        path.chmod(0o700 if path.is_dir() else 0o600)


def private_dir(path: Path) -> None:
    if any(parent.is_symlink() for parent in (path, *path.parents)):
        raise MemoryError("unsafe_path: symbolic links are not allowed.")
    path.mkdir(parents=True, exist_ok=True, mode=0o700)
    protect(path)


def read_json(path: Path) -> dict:
    if path.is_symlink():
        raise MemoryError("unsafe_path: symbolic links are not allowed.")
    if os.name == "nt":
        _windows_acl(path, apply=False)
    else:
        info = path.stat()
        if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
            raise MemoryError(
                "unsafe_path: settings must be private to the current user."
            )
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise MemoryError("invalid_input: expected a JSON object.")
    return value


def write_json(path: Path, value: dict, *, overwrite: bool = False) -> None:
    if not path.parent.exists():
        private_dir(path.parent)
    if any(parent.is_symlink() for parent in (path, *path.parents)):
        raise MemoryError("unsafe_path: symbolic links are not allowed.")
    if path.is_symlink() or (path.exists() and not overwrite):
        raise MemoryError(
            "destination_exists: choose another file or approve overwrite."
        )
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".memory-")
    temporary = Path(temporary)
    try:
        protect(temporary)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        if overwrite:
            os.replace(temporary, path)
        else:
            # Link the complete private file atomically, without replacing a destination.
            try:
                os.link(temporary, path)
            except FileExistsError as exc:
                raise MemoryError("destination_exists: choose another file.") from exc
    finally:
        temporary.unlink(missing_ok=True)


def native_keyring():
    try:
        import keyring

        backend = keyring.get_keyring()
        allowed = {
            "Windows": ("keyring.backends.Windows",),
            "Darwin": ("keyring.backends.macOS",),
            "Linux": ("keyring.backends.SecretService", "keyring.backends.kwallet"),
        }.get(platform.system(), ())
        if not type(backend).__module__.startswith(allowed) or backend.priority <= 0:
            raise MemoryError(
                "storage_unavailable: a native credential store is required."
            )
        backend.get_password(SERVICE_NAME, "access-check")
        return backend
    except Exception as exc:
        raise MemoryError(
            "storage_unavailable: cannot access the native credential store."
        ) from exc


def read_key(name: str, *, required: bool = True) -> str | None:
    try:
        value = native_keyring().get_password(SERVICE_NAME, name)
    except Exception as exc:
        raise MemoryError("storage_unavailable: cannot read the credential.") from exc
    if required and not value:
        raise MemoryError("credential_missing: set the credential in the native store.")
    return value


def write_key(name: str, value: str) -> None:
    try:
        backend = native_keyring()
        backend.set_password(SERVICE_NAME, name, value)
        if backend.get_password(SERVICE_NAME, name) != value:
            raise MemoryError("storage_unavailable: credential check failed.")
    except Exception as exc:
        raise MemoryError("storage_unavailable: cannot save the credential.") from exc


def hidden_input(prompt: str) -> str:
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            value = getpass.getpass(prompt)
        except (getpass.GetPassWarning, EOFError) as exc:
            raise MemoryError(
                "hidden_input_unavailable: use an interactive terminal."
            ) from exc
    if not value:
        raise MemoryError("invalid_input: an empty credential is not allowed.")
    return value
