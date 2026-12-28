import json
from pathlib import Path

import pandas as pd

from aura.ingestion.validation import validate_file_path


class JSONExtractor:
    def extract(self, source_path: str | Path) -> pd.DataFrame:
        path = validate_file_path(source_path)

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise TypeError("Expected a JSON array of objects")

        if not all(isinstance(record, dict) for record in data):
            raise ValueError("Every JSON array element must be an object")

        return pd.DataFrame(data)