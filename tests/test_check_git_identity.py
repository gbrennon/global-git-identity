from __future__ import annotations

import subprocess
from pathlib import Path

from global_git_identity import check_global_git_identity


def _repo(
    tmp_path: Path,
    *,
    name: str | None = "Glauber Brennon",
    email: str | None = "glauberbrennon@gmail.com",
) -> tuple[Path, dict[str, str]]:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "--quiet", str(repo)], check=True)
    global_config = tmp_path / "global.gitconfig"
    lines = ["[user]"]
    if name is not None:
        lines.append(f"\tname = {name}")
    if email is not None:
        lines.append(f"\temail = {email}")
    global_config.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return repo, {"GIT_CONFIG_GLOBAL": str(global_config)}


def test_accepts_identity_resolved_from_global_config(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)

    result = check_global_git_identity(repo, env=env)

    assert result.ok is True
    assert result.message == ""


def test_rejects_missing_global_identity(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path, name=None, email=None)

    result = check_global_git_identity(repo, env=env)

    assert result.ok is False
    assert "global Git config" in result.message


def test_rejects_local_identity_override(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)
    subprocess.run(
        ["git", "-C", str(repo), "config", "user.email", "other@example.com"],
        check=True,
    )

    result = check_global_git_identity(repo, env=env)

    assert result.ok is False
    assert "does not match" in result.message


def test_rejects_environment_identity_override(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)
    env = {**env, "GIT_AUTHOR_EMAIL": "other@example.com"}

    result = check_global_git_identity(repo, env=env)

    assert result.ok is False
    assert "does not match" in result.message
