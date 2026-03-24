# dotindex 🔍

Full-text search engine for local code repositories. Zero dependencies, pure Python.

## Features

- **Inverted Index** — Fast full-text search across your codebase
- **Regex Support** — Search with regular expressions
- **Path Search** — Find files by path patterns
- **Language Detection** — Auto-detect file types from extension
- **Smart Indexing** — Ignores .git, node_modules, build dirs

## Installation

```bash
pip install git+https://github.com/nadonghuang/dotindex.git
```

## Quick Start

### CLI

```bash
# Index and search
dotindex ./my-project "async def"
dotindex ./my-project "class.*Handler" --regex
dotindex ./my-project --path-search "test_.*\\.py"
```

### Python API

```python
from dotindex import Indexer, Searcher

indexer = Indexer("./my-project")
stats = indexer.index(extensions=[".py", ".js"])

searcher = Searcher(indexer.get_index(), indexer.get_files())
results = searcher.search("handle_request")
for r in results:
    print(f"{r.path}:{r.line_number}: {r.line_content.strip()}")

# Grouped by file
for match in searcher.grouped_results(results):
    print(f"\n{match.path} ({len(match.matches)} matches)")
```

## License

MIT © nadonghuang
