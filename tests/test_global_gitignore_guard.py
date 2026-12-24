from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from global_gitignore_guard import check_command, check_path, check_staged_paths


def _repo(tmp_path: Path) -> tuple[Path, dict[str, str]]:
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "--quiet", str(repo)], check=True)
    excludes = tmp_path / "global-ignore"
    excludes.write_text("*.secret\nignored-dir/\n", encoding="utf-8")
    config = tmp_path / "global.gitconfig"
    config.write_text(
        "[core]\n"
        f"\texcludesFile = {excludes}\n",
        encoding="utf-8",
    )
    return repo, {"GIT_CONFIG_GLOBAL": str(config)}


def test_allows_path_not_matched_by_global_excludes(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)

    result = check_path(repo, repo / "normal.py", env=env)

    assert result.allowed is True
    assert result.reason == ""


def test_reports_global_exclude_source_and_pattern(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)

    result = check_path(repo, repo / "credentials.secret", env=env)

    assert result.allowed is False
    assert result.source == str(tmp_path / "global-ignore")
    assert result.pattern == "*.secret"
    assert "global ignore" in result.reason


def test_allows_editing_an_ignored_path(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)

    result = check_command(repo, "printf changed > credentials.secret", env=env)

    assert result.allowed is True


def test_rejects_force_add_of_ignored_path(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)

    result = check_command(repo, "git add --force credentials.secret", env=env)

    assert result.allowed is False
    assert "force-add" in result.reason


@pytest.mark.parametrize(
    "command",
    [
        "git add -f credentials.secret",
        "git -c core.excludesFile=/dev/null add credentials.secret",
        "GIT_CONFIG_NOSYSTEM=1 git add credentials.secret",
        "GIT_CONFIG_GLOBAL=/tmp/other.gitconfig git add credentials.secret",
    ],
)
def test_rejects_global_ignore_bypass_commands(
    tmp_path: Path, command: str
) -> None:
    repo, env = _repo(tmp_path)

    result = check_command(repo, command, env=env)

    assert result.allowed is False
    assert "global excludes" in result.reason


def test_does_not_reject_tracked_file_matching_global_pattern(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)
    tracked = repo / "tracked.secret"
    tracked.write_text("tracked\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "add", "tracked.secret"], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "--quiet", "-m", "tracked"],
        check=True,
        env={**env, "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.com", "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.com"},
    )

    result = check_path(repo, tracked, env=env)

    assert result.allowed is True


def test_checks_staged_paths_and_rejects_ignored_path(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)
    ignored = repo / "credentials.secret"
    ignored.write_text("secret\n", encoding="utf-8")

    result = check_staged_paths(repo, ["credentials.secret"], env=env)

    assert result.allowed is False
    assert result.pattern == "*.secret"


def test_allows_existing_head_file_matching_global_pattern(tmp_path: Path) -> None:
    repo, env = _repo(tmp_path)
    tracked = repo / "tracked.secret"
    tracked.write_text("tracked\n", encoding="utf-8")
    commit_env = {
        **env,
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
    }
    subprocess.run(["git", "-C", str(repo), "add", "tracked.secret"], check=True)
    subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.com",
            "commit",
            "--quiet",
            "-m",
            "tracked",
        ],
        check=True,
        env=commit_env,
    )
    tracked.write_text("changed\n", encoding="utf-8")

    result = check_staged_paths(repo, ["tracked.secret"], env=env)

    assert result.allowed is True
