from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class IngestionStatus(str, Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    RUNNING = "RUNNING"


class IngestionError(BaseModel):
    stage: str
    error_type: str
    error_message: str
    traceback: str


class IngestionResult(BaseModel):
    ingestion_id: str
    dataset_name: str

    status: IngestionStatus

    source_path: str
    output_path: str | None = None

    record_count: int | None = None
    column_count: int | None = None

    started_at: datetime
    completed_at: datetime | None = None
    duration_seconds: float | None = None

    error: IngestionError | None = None