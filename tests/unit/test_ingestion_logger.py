import json
from datetime import UTC, datetime

import pytest

from aura.ingestion.logger import IngestionLogger
from aura.ingestion.models import (
    IngestionError,
    IngestionResult,
    IngestionStatus,
)


@pytest.fixture
def failed_ingestion_result():
    return IngestionResult(
        ingestion_id="ingestion_test123",
        dataset_name="sales",
        status=IngestionStatus.FAILED,
        source_path="datasets/sample/sales.csv",
        started_at=datetime.now(UTC),
        completed_at=datetime.now(UTC),
        duration_seconds=1.25,
        error=IngestionError(
            stage="extraction",
            error_type="ParserError",
            error_message="CSV parsing failed",
            traceback="Traceback (most recent call last):\nParserError: CSV parsing failed",
        ),
    )



def test_logger_creates_log_file(tmp_path, failed_ingestion_result):
    log_path = tmp_path / "logs" / "ingestion_attempts.jsonl"
    logger = IngestionLogger(log_path)

    returned_path = logger.log(failed_ingestion_result)

    assert returned_path == log_path
    assert log_path.exists()



def test_logger_writes_valid_json(tmp_path, failed_ingestion_result):
    log_path = tmp_path / "ingestion_attempts.jsonl"
    logger = IngestionLogger(log_path)

    logger.log(failed_ingestion_result)

    with log_path.open(encoding="utf-8") as file:
        record = json.loads(file.readline())

    assert record["ingestion_id"] == "ingestion_test123"
    assert record["status"] == "FAILED"




def test_logger_preserves_failure_details(
    tmp_path,
    failed_ingestion_result,
):
    log_path = tmp_path / "ingestion_attempts.jsonl"
    logger = IngestionLogger(log_path)

    logger.log(failed_ingestion_result)

    with log_path.open(encoding="utf-8") as file:
        record = json.loads(file.readline())

    assert record["error"]["stage"] == "extraction"
    assert record["error"]["error_type"] == "ParserError"
    assert record["error"]["error_message"] == "CSV parsing failed"
    assert "Traceback" in record["error"]["traceback"]




def test_logger_appends_multiple_records(
    tmp_path,
    failed_ingestion_result,
):
    log_path = tmp_path / "ingestion_attempts.jsonl"
    logger = IngestionLogger(log_path)

    logger.log(failed_ingestion_result)
    logger.log(failed_ingestion_result)

    with log_path.open(encoding="utf-8") as file:
        records = [json.loads(line) for line in file]

    assert len(records) == 2






