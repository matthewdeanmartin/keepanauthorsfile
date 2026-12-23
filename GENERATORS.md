# Generators and development tools

This optional record describes how project files are made. Include tools that
produce or substantially transform published work. Record versions and inputs
when needed to reproduce output. Keep private prompts and credentials out.

| Tool | Use | Inputs |
| --- | --- | --- |
| OpenAI Codex | Assisted with design, Python implementation, tests, documentation and website | Project brief, repository and local examples |
| Ruff | Formats Python source | Python files and pyproject.toml |
| Hatchling | Builds the Python distribution | Package source and pyproject.toml |
| Zensical | Builds the searchable documentation | docs/guide and zensical.toml |

Review generated changes before release. Credit human and organizational
authors in AUTHORS. Use THANKS for acknowledgments.
