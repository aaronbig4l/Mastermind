## Linting (Ruff)

Installation:

\```bash
pip install ruff
\```

Vor dem Push:

\```bash
ruff check .
\```

Automatisch fixen:

\```bash
ruff check . --fix
ruff format .
\```

Die CI führt bei jedem MR `ruff check` und `ruff format --check` automatisch aus.