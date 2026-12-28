import pandas as pd
import pytest

from aura.ingestion.extractors.json_extractor import JSONExtractor


@pytest.fixture
def extractor():
    return JSONExtractor()


@pytest.fixture
def valid_json_file(tmp_path):
    file_path = tmp_path / "sales.json"
    file_path.write_text(
        """
        [
            {"product": "Laptop", "price": 50000},
            {"product": "Phone", "price": 20000}
        ]
        """,
        encoding="utf-8",
    )
    return file_path


def test_extract_valid_json(extractor, valid_json_file):
    result = extractor.extract(valid_json_file)

    expected = pd.DataFrame(
        [
            {"product": "Laptop", "price": 50000},
            {"product": "Phone", "price": 20000},
        ]
    )

    pd.testing.assert_frame_equal(result, expected)



def test_extract_missing_file(extractor, tmp_path):
    with pytest.raises(FileNotFoundError):
        extractor.extract(tmp_path / "missing.json")


def test_extract_directory(extractor, tmp_path):
    with pytest.raises(IsADirectoryError):
        extractor.extract(tmp_path)


def test_extract_malformed_json(extractor, tmp_path):
    file_path = tmp_path / "malformed.json"
    file_path.write_text('[{"product": "Laptop"}', encoding="utf-8")

    with pytest.raises(ValueError):
        extractor.extract(file_path)


def test_extract_invalid_top_level_structure(extractor, tmp_path):
    file_path = tmp_path / "invalid.json"
    file_path.write_text(
        '{"product": "Laptop", "price": 50000}',
        encoding="utf-8",
    )

    with pytest.raises(TypeError, match="Expected a JSON array"):
        extractor.extract(file_path)



def test_extract_array_with_non_object_elements(extractor, tmp_path):
    file_path = tmp_path / "invalid_records.json"
    file_path.write_text(
        '[{"product": "Laptop"}, 123]',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Every JSON array element"):
        extractor.extract(file_path)


def test_extract_empty_json_array(extractor, tmp_path):
    file_path = tmp_path / "empty.json"
    file_path.write_text("[]", encoding="utf-8")

    result = extractor.extract(file_path)

    assert isinstance(result, pd.DataFrame)
    assert result.empty



def test_extract_json_with_inconsistent_columns(extractor, tmp_path):
    file_path = tmp_path / "inconsistent.json"
    file_path.write_text(
        """
        [
            {"product": "Laptop", "price": 50000},
            {"product": "Phone", "brand": "Samsung"}
        ]
        """,
        encoding="utf-8",
    )

    result = extractor.extract(file_path)

    assert list(result.columns) == ["product", "price", "brand"]
    assert pd.isna(result.loc[1, "price"])
    assert pd.isna(result.loc[0, "brand"])









