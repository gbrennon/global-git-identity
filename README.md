# Global Gitignore Agent Hook

Deterministic Pi and omp agent enforcement for the user's global Git
`core.excludesFile`.

## Contents

- `global-gitignore-agent-guard/scripts/global_gitignore_guard.py` — shared
  policy engine.
- `global-gitignore-agent-guard/scripts/pi_global_gitignore_guard.ts` — Pi
  global `tool_call` extension.
- `global-gitignore-agent-guard/scripts/omp_global_gitignore_guard.ts` — omp
  global `tool_call` extension.
- `global-gitignore-agent-guard/hooks/pre-commit` — optional Git-level
  defense-in-depth hook.
- `tests/test_global_gitignore_guard.py` — regression tests.

## Policy

The hook resolves `core.excludesFile` through Git itself. Ignored files remain
editable, but agents cannot force-add them or disable/replace the global
excludes configuration.

## Installation

```bash
REPO=/path/to/global-gitignore-agent-hook
mkdir -p ~/.pi/agent/extensions ~/.omp/agent/extensions

ln -sfn "$REPO/global-gitignore-agent-guard/scripts/pi_global_gitignore_guard.ts" \
  ~/.pi/agent/extensions/global_gitignore_guard.ts
ln -sfn "$REPO/global-gitignore-agent-guard/scripts/global_gitignore_guard.py" \
  ~/.pi/agent/extensions/global_gitignore_guard.py

ln -sfn "$REPO/global-gitignore-agent-guard/scripts/omp_global_gitignore_guard.ts" \
  ~/.omp/agent/extensions/global_gitignore_guard.ts
ln -sfn "$REPO/global-gitignore-agent-guard/scripts/global_gitignore_guard.py" \
  ~/.omp/agent/extensions/global_gitignore_guard.py
```

Reload Pi or restart omp after installation.

Verify the active configuration with:

```bash
git config --global --show-origin --get core.excludesFile
git check-ignore -v --no-index -- path/to/file
```
