from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter
from traceback import format_exc
from uuid import uuid4

from aura.ingestion.extractors.csv_extractor import CSVExtractor
from aura.ingestion.extractors.json_extractor import JSONExtractor
from aura.ingestion.loaders.bronze_loader import BronzeLoader
from aura.ingestion.logger import IngestionLogger
from aura.ingestion.manifest import ManifestGenerator
from aura.ingestion.models import (
    IngestionError,
    IngestionResult,
    IngestionStatus,
)
from aura.ingestion.validation import validate_name


class IngestionService:
    def __init__(
        self,
        extractor: CSVExtractor | None = None,
        loader: BronzeLoader | None = None,
        manifest_generator: ManifestGenerator | None = None,
        ingestion_logger: IngestionLogger | None = None,
        json_extractor: JSONExtractor | None = None,
    ):
        self.extractor = extractor if extractor is not None else CSVExtractor()
        self.json_extractor = (
            json_extractor if json_extractor is not None else JSONExtractor()
        )
        self.loader = loader if loader is not None else BronzeLoader()
        self.manifest_generator = (
            manifest_generator
            if manifest_generator is not None
            else ManifestGenerator()
        )
        self.ingestion_logger = (
            ingestion_logger if ingestion_logger is not None else IngestionLogger()
        )

    def ingest_csv(
        self,
        source_path: str | Path,
        dataset_name: str,
    ) -> IngestionResult:
        return self._ingest(
            source_path=source_path,
            dataset_name=dataset_name,
            extractor=self.extractor,
        )

    def ingest_json(
        self,
        source_path: str | Path,
        dataset_name: str,
    ) -> IngestionResult:
        return self._ingest(
            source_path=source_path,
            dataset_name=dataset_name,
            extractor=self.json_extractor,
        )

    def _ingest(
        self,
        source_path: str | Path,
        dataset_name: str,
        extractor: CSVExtractor | JSONExtractor,
    ) -> IngestionResult:
        ingestion_id = f"ingestion_{uuid4().hex}"

        started_at = datetime.now(UTC)
        start_counter = perf_counter()

        result = IngestionResult(
            ingestion_id=ingestion_id,
            dataset_name=dataset_name,
            status=IngestionStatus.RUNNING,
            source_path=str(source_path),
            started_at=started_at,
        )

        self.ingestion_logger.log(result)

        stage = "validation"
        output_path = None
        record_count = None
        column_count = None

        try:
            dataset_name = validate_name(dataset_name)

            stage = "extraction"
            df = extractor.extract(Path(source_path))

            record_count = len(df)
            column_count = len(df.columns)

            stage = "bronze_storage"
            output_path = self.loader.load(
                df=df,
                dataset_name=dataset_name,
                ingestion_id=ingestion_id,
            )

            stage = "manifest_generation"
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
                output_dir=output_path.parent,
            )

        except Exception as exc:
            failed_result = IngestionResult(
                ingestion_id=ingestion_id,
                dataset_name=str(dataset_name),
                status=IngestionStatus.FAILED,
                source_path=str(source_path),
                output_path=str(output_path) if output_path else None,
                record_count=record_count,
                column_count=column_count,
                started_at=started_at,
                completed_at=datetime.now(UTC),
                duration_seconds=perf_counter() - start_counter,
                error=IngestionError(
                    stage=stage,
                    error_type=type(exc).__name__,
                    error_message=str(exc),
                    traceback=format_exc(),
                ),
            )

            self.ingestion_logger.log(failed_result)
            raise

        self.ingestion_logger.log(result)

        return result
