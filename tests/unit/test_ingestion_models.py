from aura.ingestion.models import IngestionResult, IngestionStatus

from datetime import datetime, timezone

result = IngestionResult(
    ingestion_id="test-001",
    dataset_name="customers",
    status=IngestionStatus.RUNNING,
    source_path="datasets/sample/customers.csv",
    output_path="data/bronze/customers/test-001/",
    record_count=0,
    column_count=0,
    started_at=datetime.now(timezone.utc)
)

print(result.model_dump())