import shutil
from pathlib import Path

import pandas as pd

from aura.ingestion.validation import validate_name


class BronzeLoader:

    def load(self, df: pd.DataFrame, dataset_name: str, ingestion_id: str) -> Path:
        print(f"Dataset Name: {dataset_name}")
        print(f"Ingestion ID: {ingestion_id}")

        ds_name, ing_id = validate_name(dataset_name), validate_name(ingestion_id)

        if not isinstance(df, pd.DataFrame):
            raise TypeError("Expected a pandas DataFrame")

        output_dir = Path("data/bronze/") / ds_name / ing_id
        output_dir.mkdir(parents=True, exist_ok=False)

        temp_path = output_dir / "data.parquet.tmp"
        final_path = output_dir / "data.parquet"

        try:
            df.to_parquet(temp_path, engine="pyarrow", index=False)
            temp_path.rename(final_path)

        except Exception:
            shutil.rmtree(output_dir, ignore_errors=True)
            raise

        return final_path

