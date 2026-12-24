# Global Gitignore Agent Hook

Deterministic Pi and omp agent enforcement for the user's global Git
`core.excludesFile`.

## Layout

- `src/global_gitignore_guard.py` — shared policy engine.
- `src/pi_global_gitignore_guard.ts` — Pi global `tool_call` extension.
- `src/omp_global_gitignore_guard.ts` — omp global `tool_call` extension.
- `src/pre-commit` — optional Git-level defense-in-depth hook.
- `tests/test_global_gitignore_guard.py` — regression tests.

## Policy

The hook resolves `core.excludesFile` through Git itself. Ignored files remain
editable, but agents cannot force-add them or disable/replace the global
excludes configuration.

## Installation

From a clone of this repository:

```bash
REPO=/path/to/global-gitignore-agent-hook
mkdir -p ~/.pi/agent/extensions ~/.omp/agent/extensions

ln -sfn "$REPO/src/pi_global_gitignore_guard.ts" \
  ~/.pi/agent/extensions/global_gitignore_guard.ts
ln -sfn "$REPO/src/global_gitignore_guard.py" \
  ~/.pi/agent/extensions/global_gitignore_guard.py

ln -sfn "$REPO/src/omp_global_gitignore_guard.ts" \
  ~/.omp/agent/extensions/global_gitignore_guard.ts
ln -sfn "$REPO/src/global_gitignore_guard.py" \
  ~/.omp/agent/extensions/global_gitignore_guard.py
```

Reload Pi or restart omp after installation.

Verify the active configuration with:

```bash
git config --global --show-origin --get core.excludesFile
git check-ignore -v --no-index -- path/to/file
```

Run tests with:

```bash
npm test
```
