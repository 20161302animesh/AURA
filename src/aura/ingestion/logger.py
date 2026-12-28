from pathlib import Path

from aura.ingestion.models import IngestionResult


class IngestionLogger:
    def __init__(
        self,
        log_path: str | Path = "logs/ingestion_attempts.jsonl"
    ):
        self.log_path = Path(log_path)

    def log(self, result: IngestionResult) -> Path:
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

        log_entry = result.model_dump_json()

        with self.log_path.open("a", encoding="utf-8") as file:
            file.write(log_entry + "\n")

        return self.log_path