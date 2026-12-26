from pathlib import Path
import pandas as pd

def validate_file(file_path: Path) -> Path:
    if not file_path.exists():
        raise FileNotFoundError(f"Path does not exist: {file_path}")
    if not file_path.is_file():
        raise IsADirectoryError(f"Expected a file, got a directory or non-file: {file_path}")
    
    return file_path

class CSVExtractor:

    def extract(self, source_path: Path) -> pd.DataFrame:
        path = validate_file(source_path)
        df = pd.read_csv(path)
        return df