# AURA

**AI-assisted Unified Data Engineering & Analytics Platform**

AURA is a local-first, modular data engineering platform designed to ingest, process, validate, and organise heterogeneous datasets into analytics-ready data assets.

The project combines conventional data engineering practices with AI-assisted intelligence, with an emphasis on reliability, data quality, observability, and extensibility.

> **Project status:** Active development — Phase 1: Ingestion Foundation.

## Vision

AURA aims to provide a unified environment for managing data engineering workflows, from ingestion and storage to data quality assessment and AI-assisted analytics.

The long-term vision includes:

- Heterogeneous data ingestion from files, databases, and APIs.
- Medallion-inspired data organisation (Bronze, Silver, and Gold).
- Automated data profiling and quality assessment.
- Pipeline monitoring and observability.
- AI-assisted anomaly explanations and operational insights.
- Analytics-ready data access and exploration.

## Architecture

AURA follows a modular architecture in which individual components have clearly defined responsibilities.

### Current ingestion workflow

```text
              CSV Source
                  |
                  v
             CSVExtractor
                  |
                  v
              BronzeLoader
                  |
                  v
           Parquet Storage
                  |
                  v
           IngestionResult
                  |
                  v
          ManifestGenerator
                  |
                  v
           Bronze Dataset
```

### Storage organisation

```text
data/
├── bronze/
│   └── <dataset_name>/
│       └── <ingestion_id>/
│           ├── data.parquet
│           └── manifest.json
├── silver/
└── gold/
```

Bronze ingestion currently preserves individual ingestion runs rather than overwriting previous data.

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python |
| Data processing | Pandas |
| Analytical storage | Apache Parquet |
| Parquet engine | PyArrow |
| Data models | Pydantic |
| Testing | Pytest |
| Linting | Ruff |
| Version control | Git and GitHub |

The project currently uses local filesystem storage and is designed to evolve incrementally.

## Current Features

- [x] Python project structure and package configuration.
- [x] CSV extraction.
- [x] Bronze-layer Parquet storage.
- [x] Unique ingestion identifiers.
- [x] Shared input and filesystem validation.
- [x] Structured ingestion metadata.
- [x] JSON ingestion manifest generation.
- [x] CSV ingestion service coordinating the components.
- [x] Unit and integration-style tests for ingestion components.

**Current test suite: 63 passing tests.**

## Getting Started

### Prerequisites

- Python 3.13+
- Git
- PowerShell (for the development environment described below)

### Installation

Clone the repository:

```bash
git clone https://github.com/20161302animesh/AURA.git
cd AURA
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

Install the project and its dependencies:

```powershell
pip install -r requirements.txt
pip install -e .
```

### Run tests

```powershell
pytest -v
```

### Run lint checks

```powershell
ruff check src tests
```

## Development Roadmap

AURA is being developed progressively, with each component implemented and tested independently before integration.

### Phase 1 — Ingestion Foundation
- [x] Project and environment setup
- [x] CSV extraction
- [x] Bronze storage
- [x] Shared validation utilities
- [x] Manifest generation
- [x] CSV ingestion service
- [ ] JSON ingestion
- [ ] Improved ingestion failure handling
- [ ] Phase 1 documentation and release

### Phase 2 — Storage and Transformation
- [ ] Silver-layer processing
- [ ] Data cleaning and deduplication
- [ ] Schema validation and evolution
- [ ] Gold-layer transformations
- [ ] DuckDB integration

### Phase 3 — Data Quality and Observability
- [ ] Automated data profiling
- [ ] Data quality rules
- [ ] Pipeline execution logs
- [ ] Quality reporting
- [ ] Data lineage

### Phase 4 — AI-assisted Intelligence
- [ ] AI-assisted data quality explanations
- [ ] Pipeline run summaries
- [ ] Anomaly explanations
- [ ] SQL generation assistance
- [ ] Metadata-aware question answering

### Phase 5 — Orchestration and Interface
- [ ] Pipeline orchestration
- [ ] Scheduling and retries
- [ ] API layer
- [ ] Interactive dashboard

## Design Principles

AURA is being developed around the following principles:

1. **Local-first:** Core development and execution should be possible without relying on paid cloud infrastructure.
2. **Modularity:** Components should have clearly defined responsibilities.
3. **Reliability:** Data integrity and predictable failure handling take priority.
4. **Testability:** Components should be independently testable.
5. **AI as an assistant:** AI should enhance data engineering workflows, not replace deterministic processing or unrestrictedly modify datasets.
6. **Progressive development:** New capabilities should build on tested foundations.

## Project Status

AURA is an ongoing personal engineering project focused on developing practical skills in data engineering, software architecture, testing, and AI integration.

Features listed in the roadmap represent planned work and are not necessarily implemented yet.

---

**Built with Python. Developed incrementally. Designed to grow.**