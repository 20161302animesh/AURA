from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from aura.ingestion.extractors.csv_extractor import CSVExtractor
from aura.ingestion.loaders.bronze_loader import BronzeLoader
from aura.ingestion.manifest import ManifestGenerator
from aura.ingestion.models import IngestionResult, IngestionStatus


class IngestionService:
    def __init__(self):
        self.extractor = CSVExtractor()
        self.loader = BronzeLoader()
        self.manifest_generator = ManifestGenerator()

    def ingest_csv(
        self,
        source_path: str | Path,
        dataset_name: str
    ) -> IngestionResult:
        ingestion_id = f"ingestion_{uuid4().hex}"

        started_at = datetime.now(UTC)
        start_counter = perf_counter()
        df = self.extractor.extract(Path(source_path))
        output_path = self.loader.load(
            df=df,
            dataset_name=dataset_name,
            ingestion_id=ingestion_id
        )

        record_count = len(df)
        column_count = len(df.columns)

        completed_at = datetime.now(UTC)
        duration_seconds = perf_counter() - start_counter

        result = IngestionResult(
            ingestion_id=ingestion_id,
            dataset_name=dataset_name,
            status=IngestionStatus.SUCCESS,
            source_path=str(source_path),
            output_path=str(output_path),
            record_count=record_count,
            column_count=column_count,
            started_at=started_at,
            completed_at=completed_at,
            duration_seconds=duration_seconds,
        )

        self.manifest_generator.generate(
            result=result,
            output_dir=output_path.parent
        )

        return result

