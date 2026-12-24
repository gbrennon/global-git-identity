"""Enforce the user's resolved Git global excludes policy."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Mapping, Sequence

_BYPASS_PATTERNS = (
    re.compile(r"\bgit\s+(?:-c\s+)?core\.excludesFile(?:\s|=)", re.IGNORECASE),
    re.compile(r"\bGIT_CONFIG_NOSYSTEM\s*=", re.IGNORECASE),
    re.compile(r"\bGIT_CONFIG_GLOBAL\s*=", re.IGNORECASE),
)
_FORCE_ADD_PATTERN = re.compile(
    r"\bgit\s+(?:[^;&|]*\s+)?add\b[^;&|]*(?:^|\s)(?:-f|--force)(?:\s|$)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class GuardDecision:
    """Result of evaluating one agent operation."""

    allowed: bool
    reason: str = ""
    source: str | None = None
    pattern: str | None = None


def _git(cwd: Path, env: Mapping[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=False,
        env=dict(env),
    )


def _effective_env(env: Mapping[str, str] | None) -> dict[str, str]:
    return dict(os.environ if env is None else env)


def _global_excludes_file(cwd: Path, env: Mapping[str, str]) -> Path | None:
    result = _git(cwd, env, "config", "--global", "--path", "--get", "core.excludesFile")
    if result.returncode != 0 or not result.stdout.strip():
        return None
    return Path(result.stdout.strip()).expanduser().resolve()


def _relative_path(cwd: Path, path: Path) -> str:
    absolute = path if path.is_absolute() else cwd / path
    return absolute.resolve().relative_to(cwd.resolve()).as_posix()


def _is_tracked(cwd: Path, relative_path: str, env: Mapping[str, str]) -> bool:
    result = _git(cwd, env, "ls-files", "--error-unmatch", "--", relative_path)
    return result.returncode == 0


def _was_tracked_in_head(cwd: Path, relative_path: str, env: Mapping[str, str]) -> bool:
    result = _git(cwd, env, "ls-tree", "-r", "--name-only", "HEAD", "--", relative_path)
    return result.returncode == 0 and relative_path in result.stdout.splitlines()


def _ignore_match(
    cwd: Path, relative_path: str, env: Mapping[str, str]
) -> tuple[str, str] | None:
    result = _git(cwd, env, "check-ignore", "--no-index", "-v", "--", relative_path)
    if result.returncode != 0 or not result.stdout.strip():
        return None
    descriptor, _matched_path = result.stdout.rstrip("\n").split("\t", 1)
    source, _line, pattern = descriptor.split(":", 2)
    return source, pattern


def check_path(
    cwd: Path, path: Path, *, env: Mapping[str, str] | None = None
) -> GuardDecision:
    """Explain whether an untracked path is excluded by the global ignore file."""
    effective_env = _effective_env(env)
    global_file = _global_excludes_file(cwd, effective_env)
    if global_file is None:
        return GuardDecision(True)

    try:
        relative_path = _relative_path(cwd, path)
    except ValueError:
        return GuardDecision(True)

    if _is_tracked(cwd, relative_path, effective_env):
        return GuardDecision(True)

    match = _ignore_match(cwd, relative_path, effective_env)
    if match is None:
        return GuardDecision(True)

    source, pattern = match
    if Path(source).expanduser().resolve() != global_file:
        return GuardDecision(True)
    return GuardDecision(
        False,
        f"path is excluded by the global ignore file ({pattern})",
        source,
        pattern,
    )


def check_command(
    cwd: Path, command: str, *, env: Mapping[str, str] | None = None
) -> GuardDecision:
    """Reject commands that bypass global excludes or force-add files."""
    del cwd, env
    if any(pattern.search(command) for pattern in _BYPASS_PATTERNS):
        return GuardDecision(False, "command attempts to bypass the global excludes file")
    if _FORCE_ADD_PATTERN.search(command):
        return GuardDecision(False, "command attempts to force-add a path despite global excludes")
    return GuardDecision(True)


def check_staged_paths(
    cwd: Path, paths: Sequence[str], *, env: Mapping[str, str] | None = None
) -> GuardDecision:
    """Reject staged paths matching the resolved global ignore file."""
    effective_env = _effective_env(env)
    global_file = _global_excludes_file(cwd, effective_env)
    if global_file is None:
        return GuardDecision(True)

    for path in paths:
        try:
            relative_path = _relative_path(cwd, Path(path))
        except ValueError:
            continue
        if _was_tracked_in_head(cwd, relative_path, effective_env):
            continue
        match = _ignore_match(cwd, relative_path, effective_env)
        if match is None:
            continue
        source, pattern = match
        if Path(source).expanduser().resolve() == global_file:
            return GuardDecision(
                False,
                f"staged path is excluded by the global ignore file ({pattern})",
                source,
                pattern,
            )
    return GuardDecision(True)


def _main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cwd", type=Path, default=Path.cwd())
    parser.add_argument("--path", action="append", default=[])
    parser.add_argument("--command")
    parser.add_argument("--staged", action="store_true")
    args = parser.parse_args(argv)

    if args.command is not None:
        decision = check_command(args.cwd, args.command)
    elif args.staged:
        decision = check_staged_paths(args.cwd, args.path)
    elif args.path:
        decision = check_path(args.cwd, Path(args.path[0]))
    else:
        parser.error("one of --command, --staged, or --path is required")

    print(json.dumps(asdict(decision), sort_keys=True))
    return 0 if decision.allowed else 1


if __name__ == "__main__":
    raise SystemExit(_main())
