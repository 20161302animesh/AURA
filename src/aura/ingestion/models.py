from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class IngestionStatus(Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    RUNNING = "RUNNING"

class IngestionResult(BaseModel):
    ingestion_id: str
    dataset_name: str

    status: IngestionStatus

    source_path: str
    output_path: str

    record_count: int
    column_count: int

    started_at: datetime 
    completed_at: datetime | None = None
    duration_seconds: float | None = None