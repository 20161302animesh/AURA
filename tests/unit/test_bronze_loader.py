
from pathlib import Path

import pandas as pd
import pytest

from aura.ingestion.loaders.bronze_loader import BronzeLoader


@pytest.fixture
def loader(tmp_path, monkeypatch):
    """
    Create a BronzeLoader instance with its storage
    root redirected to a temporary directory.
    """
    import aura.ingestion.loaders.bronze_loader as module

    monkeypatch.chdir(tmp_path)

    return BronzeLoader()


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "customer_id": [101, 102, 103],
        "customer_name": ["Rahul", "Priya", "Amit"],
        "age": [28, 31, 25]
    })


def test_load_valid_dataframe(loader, sample_dataframe):
    # Act
    result = loader.load(
        sample_dataframe,
        "customers",
        "test-001"
    )

    # Assert
    expected_path = (
        Path("data/bronze/customers/test-001/data.parquet")
    )

    assert result == expected_path
    assert result.exists()
    assert result.is_file()
    assert result.suffix == ".parquet"

    # Verify stored data
    loaded_df = pd.read_parquet(result)

    pd.testing.assert_frame_equal(
        loaded_df,
        sample_dataframe
    )


def test_load_creates_unique_ingestion_directory(
    loader,
    sample_dataframe
):
    # Act
    result = loader.load(
        sample_dataframe,
        "customers",
        "test-002"
    )

    # Assert
    assert result.parent.is_dir()
    assert result.parent.name == "test-002"


def test_load_existing_ingestion_id(
    loader,
    sample_dataframe
):
    # Arrange
    loader.load(
        sample_dataframe,
        "customers",
        "test-003"
    )

    # Act and Assert
    with pytest.raises(FileExistsError):
        loader.load(
            sample_dataframe,
            "customers",
            "test-003"
        )


@pytest.mark.parametrize(
    "dataset_name",
    [
        "../customers",
        "customer/data",
        "customer data",
        "",
        " "
    ]
)
def test_load_invalid_dataset_name(
    loader,
    sample_dataframe,
    dataset_name
):
    with pytest.raises(ValueError):
        loader.load(
            sample_dataframe,
            dataset_name,
            "test-004"
        )


@pytest.mark.parametrize(
    "ingestion_id",
    [
        "../test",
        "test/001",
        "test 001",
        "",
        " "
    ]
)
def test_load_invalid_ingestion_id(
    loader,
    sample_dataframe,
    ingestion_id
):
    with pytest.raises(ValueError):
        loader.load(
            sample_dataframe,
            "customers",
            ingestion_id
        )


def test_load_invalid_dataframe(loader):
    with pytest.raises(TypeError):
        loader.load(
            {"customer_id": [101, 102]},
            "customers",
            "test-005"
        )


def test_load_cleans_up_after_write_failure(
    loader,
    sample_dataframe,
    monkeypatch
):
    # Arrange
    def mock_to_parquet(*args, **kwargs):
        raise OSError("Simulated Parquet write failure")

    monkeypatch.setattr(
        pd.DataFrame,
        "to_parquet",
        mock_to_parquet
    )

    # Act and Assert
    with pytest.raises(
        OSError,
        match="Simulated Parquet write failure"
    ):
        loader.load(
            sample_dataframe,
            "customers",
            "test-006"
        )

    # Verify incomplete directory was removed
    output_dir = Path(
        "data/bronze/customers/test-006"
    )

    assert not output_dir.exists()


def test_load_preserves_previous_ingestion(
    loader,
    sample_dataframe
):
    # Arrange
    first_result = loader.load(
        sample_dataframe,
        "customers",
        "test-007"
    )

    original_df = pd.read_parquet(first_result)

    # Act: Perform another ingestion
    second_result = loader.load(
        sample_dataframe,
        "customers",
        "test-008"
    )

    # Assert
    assert first_result.exists()
    assert second_result.exists()

    pd.testing.assert_frame_equal(
        pd.read_parquet(first_result),
        original_df
    )
