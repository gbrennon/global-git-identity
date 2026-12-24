---
name: global-git-identity
description: Use when an agent is about to create a Git commit, especially in a worktree, container, remote session, or environment where the user's global Git configuration may be unavailable
---

# Global Git Identity

## Core principle

Agents commit as the human user. Git's global `user.name` and `user.email` are
mandatory. Never invent, guess, or inject an agent identity.

## Required preflight

Before staging or committing, run the bundled checker from the repository root:

```bash
python3 /path/to/global-git-identity/scripts/global_git_identity.py
```

The check must pass before continuing. It verifies that:

- `git config --global user.name` exists.
- `git config --global user.email` exists.
- Git's resolved author identity matches both global values.
- Git's resolved committer identity matches both global values.

If it fails, stop and ask the user to configure their global Git identity. Do
not set a repository-local identity, use `--author`, set `GIT_AUTHOR_*` or
`GIT_COMMITTER_*`, or substitute an agent identity.

## Automatic enforcement

For repositories using pre-commit, add the checker as the first local hook:

```yaml
- repo: local
  hooks:
    - id: global-git-identity
      name: require global Git identity
      entry: python3 /path/to/global-git-identity/scripts/global_git_identity.py
      language: system
      pass_filenames: false
      stages: [pre-commit]
```

Agents still run the preflight explicitly; hooks are a second enforcement
layer, not permission to skip the check.

## Common mistakes

| Mistake | Correct response |
| --- | --- |
| Global config is missing | Stop and ask the user to configure it |
| A worktree has a local override | Remove the override; do not accept it |
| `GIT_AUTHOR_*` is set by a runner | Clear it and rerun the check |
| A commit fails because identity is unavailable | Fix the user's environment, never guess |

**Red flag:** any proposed `git config user.*`, `git commit --author`, or
`--no-verify` command means stop and re-run the preflight.
