$dirs = @(
    "src/aura/ingestion/connectors",
    "src/aura/ingestion/extractors",
    "src/aura/ingestion/loaders",
    "src/aura/storage",
    "src/aura/common",
    "configs",
    "datasets/sample",
    "datasets/generated",
    "data/bronze",
    "data/silver",
    "data/gold",
    "logs",
    "tests/unit",
    "tests/integration",
    "docs/architecture",
    "docs/adr",
    "scripts"
)

foreach ($dir in $dirs) {
    New-Item -ItemType Directory -Force -Path $dir
}