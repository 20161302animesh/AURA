# general imports
import json
from pathlib import Path

# custom imports
from aura.ingestion.models import IngestionResult
from aura.ingestion.validation import validate_directory_path


class ManifestGenerator:

    def generate(self, result: IngestionResult, output_dir: str | Path) -> Path:
        output_dir = validate_directory_path(output_dir)

        manifest_path = output_dir / "manifest.json"
        if manifest_path.exists():
            raise FileExistsError(
                f"Manifest already exists: {manifest_path}"
            )
        
        manifest_data = result.model_dump(mode="json")

        temp_path = output_dir / "manifest.json.tmp"

        temp_created = False
        try:
            with temp_path.open("x", encoding="utf-8") as file:
                temp_created = True
                json.dump(manifest_data, file, indent=4)

            temp_path.rename(manifest_path)

        except Exception:
            if temp_created and temp_path.exists():
                temp_path.unlink()
            raise

        return manifest_path


