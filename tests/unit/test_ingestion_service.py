import json
from pathlib import Path

import pytest

from aura.ingestion.extractors.csv_extractor import CSVExtractor
from aura.ingestion.loaders.bronze_loader import BronzeLoader
from aura.ingestion.manifest import ManifestGenerator
from aura.ingestion.models import IngestionStatus
from aura.ingestion.service import IngestionService


def test_ingest_csv_successfully(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    # Arrange: create a sample CSV
    source_dir = tmp_path / "datasets" / "sample"
    source_dir.mkdir(parents=True)

    source_path = source_dir / "customers.csv"
    source_path.write_text(
        "id,name,city\n"
        "1,Alice,Mumbai\n"
        "2,Bob,Delhi\n"
        "3,Charlie,Pune\n",
        encoding="utf-8"
    )

    # Act: execute ingestion
    service = IngestionService()

    result = service.ingest_csv(
        source_path=source_path,
        dataset_name="customers"
    )

    # Assert: verify ingestion metadata
    assert result.status == IngestionStatus.SUCCESS
    assert result.dataset_name == "customers"
    assert result.record_count == 3
    assert result.column_count == 3
    assert result.completed_at is not None
    assert result.duration_seconds is not None

    # Assert: verify Bronze output
    output_path = tmp_path / result.output_path
    assert output_path.exists()
    assert output_path.name == "data.parquet"

    # Assert: verify manifest
    manifest_path = output_path.parent / "manifest.json"
    assert manifest_path.exists()

    with manifest_path.open("r", encoding="utf-8") as file:
        manifest_data = json.load(file)

    assert manifest_data["ingestion_id"] == result.ingestion_id
    assert manifest_data["status"] == "SUCCESS"
    assert manifest_data["record_count"] == 3


def test_ingest_csv_rejects_missing_source(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    missing_path = tmp_path / "missing.csv"

    service = IngestionService()

    with pytest.raises(FileNotFoundError):
        service.ingest_csv(
            source_path=missing_path,
            dataset_name="customers"
        )

    bronze_dir = tmp_path / "data" / "bronze"

    assert not bronze_dir.exists()


def test_ingest_csv_rejects_directory_source(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    source_dir = tmp_path / "datasets"
    source_dir.mkdir()

    service = IngestionService()

    with pytest.raises(IsADirectoryError):
        service.ingest_csv(source_dir, "customers")

    assert not (tmp_path / "data" / "bronze").exists()



def test_ingest_csv_rejects_invalid_dataset_name(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "customers.csv"
    source_path.write_text(
        "id,name\n1,Alice\n",
        encoding="utf-8"
    )

    service = IngestionService()

    def extraction_should_not_run(*args, **kwargs):
        raise AssertionError("Extraction should not have started")

    monkeypatch.setattr(
        service.extractor,
        "extract",
        extraction_should_not_run
    )

    with pytest.raises(ValueError):
        service.ingest_csv(source_path, "../customers")

    assert not (tmp_path / "data" / "bronze").exists()



def test_ingest_csv_propagates_bronze_loader_failure(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "customers.csv"
    source_path.write_text(
        "id,name\n1,Alice\n",
        encoding="utf-8"
    )

    service = IngestionService()

    def simulate_storage_failure(*args, **kwargs):
        raise OSError("Simulated storage failure")

    monkeypatch.setattr(
        service.loader,
        "load",
        simulate_storage_failure
    )

    with pytest.raises(OSError, match="Simulated storage failure"):
        service.ingest_csv(source_path, "customers")

    assert not (tmp_path / "data" / "bronze").exists()



def test_ingest_csv_propagates_manifest_failure(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "customers.csv"
    source_path.write_text(
        "id,name\n1,Alice\n",
        encoding="utf-8"
    )

    service = IngestionService()

    def simulate_manifest_failure(*args, **kwargs):
        raise OSError("Simulated manifest failure")

    monkeypatch.setattr(
        service.manifest_generator,
        "generate",
        simulate_manifest_failure
    )

    with pytest.raises(OSError, match="Simulated manifest failure"):
        service.ingest_csv(source_path, "customers")

    bronze_dir = tmp_path / "data" / "bronze" / "customers"

    assert bronze_dir.exists()

    ingestion_dirs = list(bronze_dir.iterdir())
    assert len(ingestion_dirs) == 1

    assert (ingestion_dirs[0] / "data.parquet").exists()
    assert not (ingestion_dirs[0] / "manifest.json").exists()




def test_ingest_csv_accepts_string_source_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "customers.csv"
    source_path.write_text(
        "id,name\n1,Alice\n",
        encoding="utf-8"
    )

    service = IngestionService()

    result = service.ingest_csv(
        source_path=str(source_path),
        dataset_name="customers"
    )

    assert result.status == IngestionStatus.SUCCESS
    assert result.record_count == 1



def test_ingest_csv_generates_unique_ingestion_ids(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "customers.csv"
    source_path.write_text(
        "id,name\n1,Alice\n",
        encoding="utf-8"
    )

    service = IngestionService()

    first_result = service.ingest_csv(source_path, "customers")
    second_result = service.ingest_csv(source_path, "customers")

    assert first_result.ingestion_id != second_result.ingestion_id
    assert first_result.output_path != second_result.output_path

    assert Path(first_result.output_path).exists()
    assert Path(second_result.output_path).exists()



def test_ingest_csv_returns_correct_metadata(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "customers.csv"
    source_path.write_text(
        "id,name,city\n"
        "1,Alice,Mumbai\n"
        "2,Bob,Delhi\n",
        encoding="utf-8"
    )

    service = IngestionService()

    result = service.ingest_csv(source_path, "customers")

    assert result.source_path == str(source_path)
    assert result.dataset_name == "customers"
    assert result.record_count == 2
    assert result.column_count == 3
    assert result.started_at.tzinfo is not None
    assert result.completed_at >= result.started_at
    assert result.duration_seconds >= 0



def test_ingestion_service_accepts_injected_dependencies():
    extractor = CSVExtractor()
    loader = BronzeLoader()
    manifest_generator = ManifestGenerator()

    service = IngestionService(
        extractor=extractor,
        loader=loader,
        manifest_generator=manifest_generator,
    )

    assert service.extractor is extractor
    assert service.loader is loader
    assert service.manifest_generator is manifest_generator




def test_ingestion_service_creates_default_dependencies():
    service = IngestionService()

    assert isinstance(service.extractor, CSVExtractor)
    assert isinstance(service.loader, BronzeLoader)
    assert isinstance(service.manifest_generator, ManifestGenerator)






