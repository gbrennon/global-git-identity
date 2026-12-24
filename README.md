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

## Global Gitignore enforcement

- `global-gitignore-agent-guard/scripts/global_gitignore_guard.py` resolves and
  enforces the user's global `core.excludesFile`.
- Pi and omp adapters block force-add and Git configuration bypasses before tool
  execution.
- `global-gitignore-agent-guard/hooks/pre-commit` is a Git-level defense in
  depth.

Ignored files remain editable; they cannot be force-added by the guard. See
`global-gitignore-agent-guard/README.md` for installation.
