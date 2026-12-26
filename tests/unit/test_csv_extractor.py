from pathlib import Path

import pandas as pd
import pytest
from pandas.errors import EmptyDataError, ParserError

from aura.ingestion.extractors.csv_extractor import CSVExtractor


@pytest.fixture
def extractor():
    return CSVExtractor()


def test_extract_valid_csv(extractor, tmp_path):
    # Arrange
    source = tmp_path / "customers.csv"
    source.write_text(
        "customer_id,name,age\n"
        "101,Rahul,28\n"
        "102,Priya,31\n",
        encoding="utf-8"
    )

    expected = pd.DataFrame({
        "customer_id": [101, 102],
        "name": ["Rahul", "Priya"],
        "age": [28, 31]
    })

    # Act
    result = extractor.extract(source)

    # Assert
    pd.testing.assert_frame_equal(result, expected)


def test_extract_missing_file(extractor, tmp_path):
    source = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        extractor.extract(source)


def test_extract_directory_instead_of_file(extractor, tmp_path):
    source = tmp_path / "customers"
    source.mkdir()

    with pytest.raises(IsADirectoryError):
        extractor.extract(source)


def test_extract_empty_csv_with_headers(extractor, tmp_path):
    source = tmp_path / "empty.csv"
    source.write_text(
        "customer_id,name,age\n",
        encoding="utf-8"
    )

    result = extractor.extract(source)

    assert isinstance(result, pd.DataFrame)
    assert result.empty
    assert list(result.columns) == ["customer_id", "name", "age"]


def test_extract_malformed_csv(extractor, tmp_path):
    source = tmp_path / "malformed.csv"
    source.write_text(
        "customer_id,name\n"
        "101,Rahul\n"
        "102,Priya,31\n",
        encoding="utf-8"
    )

    with pytest.raises(ParserError):
        extractor.extract(source)


def test_extract_csv_without_headers(extractor, tmp_path):
    source = tmp_path / "empty_no_headers.csv"
    source.write_text("", encoding="utf-8")

    with pytest.raises(EmptyDataError):
        extractor.extract(source)
