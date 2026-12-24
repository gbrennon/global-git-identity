# Global Gitignore Agent Guard

Deterministic enforcement for agents that must respect the user's resolved Git
`core.excludesFile`.

## Policy

- The guard resolves the active file with `git config --global --path --get core.excludesFile`.
- Ignored files may still be read or edited when a task requires it.
- `git add -f`, `git add --force`, alternate global configs, and disabled
  `core.excludesFile` settings are blocked.
- The pre-commit hook rejects newly staged paths matching the global ignore.
  Files already tracked in `HEAD` remain valid even if an ignore pattern later
  matches them.

## Diagnostics

```bash
git config --global --show-origin --get core.excludesFile
git check-ignore -v --no-index -- path/to/file
```

## Pi

Copy or link `scripts/pi_global_gitignore_guard.ts` into
`~/.pi/agent/extensions/`, then restart Pi or run `/reload`.

## omp

Copy or link `scripts/omp_global_gitignore_guard.ts` into
`~/.omp/agent/extensions/`, then restart omp and verify it appears in
`/extensions`.

Both adapters call the same Python policy engine, so they do not duplicate Git
configuration logic.

## Git defense in depth

Install `hooks/pre-commit` under the directory configured by the user's global
`core.hooksPath`. The guard does not modify Git configuration automatically.
