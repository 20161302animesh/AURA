import json
from pathlib import Path

import pytest

from aura.ingestion.extractors.csv_extractor import CSVExtractor
from aura.ingestion.loaders.bronze_loader import BronzeLoader
from aura.ingestion.logger import IngestionLogger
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



def test_ingestion_service_logs_running_and_success(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    service = IngestionService()

    source_path = tmp_path / "sales.csv"
    source_path.write_text(
        "product,amount\nLaptop,50000\nPhone,20000\n",
        encoding="utf-8",
    )

    service.ingest_csv(
        source_path=source_path,
        dataset_name="sales",
    )

    log_path = tmp_path / "logs" / "ingestion_attempts.jsonl"

    with log_path.open(encoding="utf-8") as file:
        records = [json.loads(line) for line in file]

    assert len(records) == 2
    assert records[0]["status"] == "RUNNING"
    assert records[1]["status"] == "SUCCESS"
    assert records[0]["ingestion_id"] == records[1]["ingestion_id"]



def test_ingestion_service_logs_extraction_failure(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    service = IngestionService()

    source_path = tmp_path / "sales.csv"
    source_path.write_text(
        "product,amount\nLaptop,50000\n",
        encoding="utf-8",
    )

    def failing_extract(source_path):
        raise ValueError("Simulated extraction failure")

    monkeypatch.setattr(
        service.extractor,
        "extract",
        failing_extract,
    )

    with pytest.raises(ValueError, match="Simulated extraction failure"):
        service.ingest_csv(
            source_path=source_path,
            dataset_name="sales",
        )

    log_path = tmp_path / "logs" / "ingestion_attempts.jsonl"

    with log_path.open(encoding="utf-8") as file:
        records = [json.loads(line) for line in file]

    assert len(records) == 2
    assert records[0]["status"] == "RUNNING"
    assert records[1]["status"] == "FAILED"

    failure = records[1]

    assert failure["error"]["stage"] == "extraction"
    assert failure["error"]["error_type"] == "ValueError"
    assert failure["error"]["error_message"] == (
        "Simulated extraction failure"
    )
    assert "Traceback" in failure["error"]["traceback"]


def test_ingestion_service_logs_bronze_storage_failure(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    service = IngestionService()

    source_path = tmp_path / "sales.csv"
    source_path.write_text(
        "product,amount\nLaptop,50000\n",
        encoding="utf-8",
    )

    def failing_load(*args, **kwargs):
        raise OSError("Simulated Bronze storage failure")

    monkeypatch.setattr(
        service.loader,
        "load",
        failing_load,
    )

    with pytest.raises(OSError, match="Simulated Bronze storage failure"):
        service.ingest_csv(
            source_path=source_path,
            dataset_name="sales",
        )

    log_path = tmp_path / "logs" / "ingestion_attempts.jsonl"

    with log_path.open(encoding="utf-8") as file:
        records = [json.loads(line) for line in file]

    failure = records[-1]

    assert failure["status"] == "FAILED"
    assert failure["error"]["stage"] == "bronze_storage"
    assert failure["error"]["error_type"] == "OSError"
    assert "Traceback" in failure["error"]["traceback"]


def test_ingestion_service_logs_manifest_failure(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    service = IngestionService()

    source_path = tmp_path / "sales.csv"
    source_path.write_text(
        "product,amount\nLaptop,50000\n",
        encoding="utf-8",
    )

    def failing_generate(*args, **kwargs):
        raise OSError("Simulated manifest generation failure")

    monkeypatch.setattr(
        service.manifest_generator,
        "generate",
        failing_generate,
    )

    with pytest.raises(
        OSError,
        match="Simulated manifest generation failure",
    ):
        service.ingest_csv(
            source_path=source_path,
            dataset_name="sales",
        )

    log_path = tmp_path / "logs" / "ingestion_attempts.jsonl"

    with log_path.open(encoding="utf-8") as file:
        records = [json.loads(line) for line in file]

    failure = records[-1]

    assert failure["status"] == "FAILED"
    assert failure["error"]["stage"] == "manifest_generation"
    assert failure["error"]["error_type"] == "OSError"
    assert "Traceback" in failure["error"]["traceback"]

    bronze_files = list(
        (tmp_path / "data" / "bronze" / "sales").rglob("data.parquet")
    )

    assert len(bronze_files) == 1



def test_ingestion_service_logs_validation_failure(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    service = IngestionService()

    with pytest.raises(ValueError):
        service.ingest_csv(
            source_path="sales.csv",
            dataset_name="invalid dataset name",
        )

    log_path = tmp_path / "logs" / "ingestion_attempts.jsonl"

    with log_path.open(encoding="utf-8") as file:
        records = [json.loads(line) for line in file]

    assert len(records) == 2
    assert records[0]["status"] == "RUNNING"
    assert records[1]["status"] == "FAILED"

    failure = records[1]

    assert failure["error"]["stage"] == "validation"
    assert failure["error"]["error_type"] == "ValueError"
    assert failure["error"]["traceback"]



def test_ingestion_service_surfaces_initial_logger_failure(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    service = IngestionService()

    def failing_log(result):
        raise OSError("Simulated logger failure")

    monkeypatch.setattr(
        service.ingestion_logger,
        "log",
        failing_log,
    )

    with pytest.raises(OSError, match="Simulated logger failure"):
        service.ingest_csv(
            source_path="sales.csv",
            dataset_name="sales",
        )


def test_ingestion_service_supports_logger_dependency_injection(tmp_path):
    injected_logger = IngestionLogger(
        tmp_path / "custom_ingestion_log.jsonl"
    )

    service = IngestionService(
        ingestion_logger=injected_logger,
    )

    assert service.ingestion_logger is injected_logger

    default_service = IngestionService()

    assert isinstance(default_service.ingestion_logger, IngestionLogger)



def test_ingestion_service_successful_json_ingestion(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "sales.json"
    source_path.write_text(
        """
        [
            {"product": "Laptop", "price": 50000},
            {"product": "Phone", "price": 20000}
        ]
        """,
        encoding="utf-8",
    )

    service = IngestionService()

    result = service.ingest_json(
        source_path=source_path,
        dataset_name="sales",
    )

    assert result.status == IngestionStatus.SUCCESS
    assert result.record_count == 2
    assert result.column_count == 2

    assert Path(result.output_path).exists()
    assert Path(result.output_path).suffix == ".parquet"

    assert (Path(result.output_path).parent / "manifest.json").exists()



def test_ingestion_service_logs_json_lifecycle(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "sales.json"
    source_path.write_text(
        '[{"product": "Laptop", "price": 50000}]',
        encoding="utf-8",
    )

    service = IngestionService()

    service.ingest_json(
        source_path=source_path,
        dataset_name="sales",
    )

    log_path = tmp_path / "logs" / "ingestion_attempts.jsonl"

    with log_path.open(encoding="utf-8") as file:
        records = [json.loads(line) for line in file]

    assert len(records) == 2
    assert records[0]["status"] == "RUNNING"
    assert records[1]["status"] == "SUCCESS"
    assert records[0]["ingestion_id"] == records[1]["ingestion_id"]



def test_ingestion_service_logs_json_extraction_failure(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "sales.json"
    source_path.write_text(
        '[{"product": "Laptop"}',
        encoding="utf-8",
    )

    service = IngestionService()

    with pytest.raises(ValueError):
        service.ingest_json(
            source_path=source_path,
            dataset_name="sales",
        )

    log_path = tmp_path / "logs" / "ingestion_attempts.jsonl"

    with log_path.open(encoding="utf-8") as file:
        records = [json.loads(line) for line in file]

    assert len(records) == 2
    assert records[0]["status"] == "RUNNING"
    assert records[1]["status"] == "FAILED"

    failure = records[1]

    assert failure["error"]["stage"] == "extraction"
    assert failure["error"]["error_type"] == "JSONDecodeError"
    assert failure["error"]["traceback"]



def test_ingestion_service_json_manifest_metadata(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "sales.json"
    source_path.write_text(
        """
        [
            {"product": "Laptop", "price": 50000},
            {"product": "Phone", "price": 20000}
        ]
        """,
        encoding="utf-8",
    )

    service = IngestionService()

    result = service.ingest_json(
        source_path=source_path,
        dataset_name="sales",
    )

    manifest_path = Path(result.output_path).parent / "manifest.json"

    with manifest_path.open(encoding="utf-8") as file:
        manifest = json.load(file)

    assert manifest["dataset_name"] == "sales"
    assert manifest["status"] == "SUCCESS"
    assert manifest["record_count"] == 2
    assert manifest["column_count"] == 2
    assert manifest["source_path"] == str(source_path)
    assert manifest["ingestion_id"] == result.ingestion_id



def test_ingestion_service_accepts_json_string_path(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    source_path = tmp_path / "sales.json"
    source_path.write_text(
        '[{"product": "Laptop", "price": 50000}]',
        encoding="utf-8",
    )

    service = IngestionService()

    result = service.ingest_json(
        source_path="sales.json",
        dataset_name="sales",
    )

    assert result.status == IngestionStatus.SUCCESS
    assert result.record_count == 1











