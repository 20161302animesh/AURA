import pytest

from aura.ingestion.validation import (
    validate_directory_path,
    validate_file_path,
    validate_name,
)


@pytest.mark.parametrize(
    "name",
    [
        "customers",
        "customer_data",
        "ingestion-001",
        "Dataset123",
    ],
)
def test_validate_name_accepts_valid_names(name):
    assert validate_name(name) == name

@pytest.mark.parametrize(
    "name",
    [
        "",
        "customer data",
        "../customers",
        "customer/data",
        "customer.data",
    ],
)
def test_validate_name_rejects_invalid_names(name):
    with pytest.raises(ValueError):
        validate_name(name)

def test_validate_file_path_accepts_existing_file(tmp_path):
    file_path = tmp_path / "sample.csv"
    file_path.write_text("id,name\n1,Alice\n")

    assert validate_file_path(file_path) == file_path

def test_validate_file_path_rejects_missing_file(tmp_path):
    file_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        validate_file_path(file_path)

def test_validate_file_path_rejects_directory(tmp_path):
    directory_path = tmp_path / "datasets"
    directory_path.mkdir()

    with pytest.raises(IsADirectoryError):
        validate_file_path(directory_path)

def test_validate_directory_path_accepts_existing_directory(tmp_path):
    directory_path = tmp_path / "datasets"
    directory_path.mkdir()

    assert validate_directory_path(directory_path) == directory_path

def test_validate_directory_path_rejects_missing_directory(tmp_path):
    directory_path = tmp_path / "missing"

    with pytest.raises(FileNotFoundError):
        validate_directory_path(directory_path)

def test_validate_directory_path_rejects_file(tmp_path):
    file_path = tmp_path / "sample.csv"
    file_path.write_text("id,name\n1,Alice\n")

    with pytest.raises(NotADirectoryError):
        validate_directory_path(file_path)

def test_validate_file_path_accepts_string(tmp_path):
    file_path = tmp_path / "sample.csv"
    file_path.write_text("id,name\n1,Alice\n")

    assert validate_file_path(str(file_path)) == file_path

def test_validate_directory_path_accepts_string(tmp_path):
    directory_path = tmp_path / "datasets"
    directory_path.mkdir()

    assert validate_directory_path(str(directory_path)) == directory_path

@pytest.mark.parametrize("invalid_path", [None, 123, 3.14])
def test_validate_file_path_rejects_invalid_types(invalid_path):
    with pytest.raises(TypeError):
        validate_file_path(invalid_path)

@pytest.mark.parametrize("invalid_path", [None, 123, 3.14])
def test_validate_directory_path_rejects_invalid_types(invalid_path):
    with pytest.raises(TypeError):
        validate_directory_path(invalid_path)


