## Linting (Ruff)

Installation:

`pip install ruff`

Vor dem Push:

`ruff check .`

Automatisch fixen:

```
ruff check . --fix
ruff format .
```

Die CI führt bei jedem MR `ruff check` und `ruff format --check` automatisch aus.