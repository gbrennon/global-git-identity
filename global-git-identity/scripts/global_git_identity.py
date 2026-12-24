"""Require commits to use the user's global Git identity."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

_IDENTITY_RE = re.compile(r"^(?P<name>.+) <(?P<email>[^>]+)> ")


@dataclass(frozen=True)
class IdentityCheck:
    """Result of validating the effective Git identity."""

    ok: bool
    message: str = ""


def _git(cwd: Path, env: Mapping[str, str], *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=False,
        env=dict(env),
    )
    if result.returncode != 0:
        return ""
    return result.stdout.strip()


def _resolved_identity(value: str) -> tuple[str, str] | None:
    match = _IDENTITY_RE.match(value)
    if match is None:
        return None
    return match.group("name"), match.group("email")


def check_global_git_identity(
    cwd: Path, *, env: Mapping[str, str] | None = None
) -> IdentityCheck:
    """Ensure Git's author and committer identities match global config."""
    effective_env = dict(os.environ if env is None else env)
    global_name = _git(cwd, effective_env, "config", "--global", "--get", "user.name")
    global_email = _git(cwd, effective_env, "config", "--global", "--get", "user.email")
    if not global_name or not global_email:
        return IdentityCheck(
            False,
            "global Git config must define user.name and user.email before committing.",
        )

    expected = (global_name, global_email)
    for role, variable in (("author", "GIT_AUTHOR_IDENT"), ("committer", "GIT_COMMITTER_IDENT")):
        identity = _resolved_identity(_git(cwd, effective_env, "var", variable))
        if identity != expected:
            return IdentityCheck(
                False,
                f"Git {role} identity does not match the global Git config "
                f"({global_name} <{global_email}>).",
            )

    return IdentityCheck(True)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the identity check from the current repository."""
    del argv
    result = check_global_git_identity(Path.cwd())
    if not result.ok:
        print(f"error: {result.message}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
