from pathlib import Path

import pandas as pd

from aura.ingestion.validation import validate_file_path


class CSVExtractor:

    def extract(self, source_path: Path) -> pd.DataFrame:
        path = validate_file_path(source_path)
        df = pd.read_csv(path)
        return df