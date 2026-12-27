from datetime import UTC, datetime

from aura.ingestion.models import IngestionResult, IngestionStatus

result = IngestionResult(
    ingestion_id="test-001",
    dataset_name="customers",
    status=IngestionStatus.RUNNING,
    source_path="datasets/sample/customers.csv",
    output_path="data/bronze/customers/test-001/",
    record_count=0,
    column_count=0,
    started_at=datetime.now(UTC)
)

print(result.model_dump())