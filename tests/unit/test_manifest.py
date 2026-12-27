import json
from datetime import datetime
from pathlib import Path

import pytest

from aura.ingestion.manifest import ManifestGenerator
from aura.ingestion.models import IngestionResult, IngestionStatus


@pytest.fixture
def ingestion_result():
    return IngestionResult(
        ingestion_id="ingestion_001",
        dataset_name="customers",
        status=IngestionStatus.SUCCESS,
        source_path="customers.csv",
        output_path="data.parquet",
        record_count=100,
        column_count=5,
        started_at=datetime(2026, 12, 27, 10, 0, 0),
        completed_at=None,
        duration_seconds=None,
    )



def test_generate_creates_manifest(tmp_path, ingestion_result):
    generator = ManifestGenerator()

    manifest_path = generator.generate(ingestion_result, tmp_path)

    assert manifest_path.exists()
    assert manifest_path.name == "manifest.json"

    with manifest_path.open("r", encoding="utf-8") as file:
        manifest_data = json.load(file)

    assert manifest_data["dataset_name"] == "customers"
    assert manifest_data["status"] == "SUCCESS"
    assert manifest_data["record_count"] == 100


def test_generate_rejects_existing_manifest(tmp_path, ingestion_result):
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        '{"existing": true}',
        encoding="utf-8"
    )

    generator = ManifestGenerator()

    with pytest.raises(FileExistsError):
        generator.generate(ingestion_result, tmp_path)

    assert manifest_path.read_text(encoding="utf-8") == '{"existing": true}'


def test_generate_rejects_missing_output_directory(tmp_path, ingestion_result):
    output_dir = tmp_path / "missing"

    generator = ManifestGenerator()

    with pytest.raises(FileNotFoundError):
        generator.generate(ingestion_result, output_dir)


def test_generate_accepts_string_output_path(tmp_path, ingestion_result):
    generator = ManifestGenerator()

    manifest_path = generator.generate(
        ingestion_result,
        str(tmp_path)
    )

    assert isinstance(manifest_path, Path)
    assert manifest_path.exists()


def test_generate_rejects_file_as_output_directory(
    tmp_path, ingestion_result
):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Some content", encoding="utf-8")

    generator = ManifestGenerator()

    with pytest.raises(NotADirectoryError):
        generator.generate(ingestion_result, file_path)


def test_generate_serializes_optional_fields(tmp_path, ingestion_result):
    generator = ManifestGenerator()

    manifest_path = generator.generate(ingestion_result, tmp_path)

    with manifest_path.open("r", encoding="utf-8") as file:
        manifest_data = json.load(file)

    assert manifest_data["completed_at"] is None
    assert manifest_data["duration_seconds"] is None


def test_generate_preserves_existing_temp_file(
    tmp_path, ingestion_result
):
    temp_path = tmp_path / "manifest.json.tmp"
    temp_path.write_text("Previous temporary data", encoding="utf-8")

    generator = ManifestGenerator()

    with pytest.raises(FileExistsError):
        generator.generate(ingestion_result, tmp_path)

    assert temp_path.read_text(encoding="utf-8") == "Previous temporary data"
    assert not (tmp_path / "manifest.json").exists()



def test_generate_cleans_up_temp_file_on_write_failure(
    tmp_path, ingestion_result, monkeypatch
):
    def simulate_write_failure(*args, **kwargs):
        raise OSError("Simulated write failure")

    monkeypatch.setattr(
        "aura.ingestion.manifest.json.dump",
        simulate_write_failure
    )

    generator = ManifestGenerator()

    with pytest.raises(OSError, match="Simulated write failure"):
        generator.generate(ingestion_result, tmp_path)

    assert not (tmp_path / "manifest.json.tmp").exists()
    assert not (tmp_path / "manifest.json").exists()



def test_generate_cleans_up_temp_file_on_rename_failure(
    tmp_path, ingestion_result, monkeypatch
):
    def simulate_rename_failure(self, target):
        raise OSError("Simulated rename failure")

    monkeypatch.setattr(
        Path,
        "rename",
        simulate_rename_failure
    )

    generator = ManifestGenerator()

    with pytest.raises(OSError, match="Simulated rename failure"):
        generator.generate(ingestion_result, tmp_path)

    assert not (tmp_path / "manifest.json.tmp").exists()
    assert not (tmp_path / "manifest.json").exists()


