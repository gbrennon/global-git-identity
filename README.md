# global-git-identity

Standalone agent skill that requires commits to use the human user's global Git
identity.

## Contents

- `global-git-identity/SKILL.md` — agent guidance.
- `global-git-identity/scripts/global_git_identity.py` — deterministic checker.
- `tests/` — checker regression tests.

The checker fails when global `user.name` or `user.email` is missing, or when
local configuration or environment variables change Git's resolved author or
committer identity.
