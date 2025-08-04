import pandas as pd
import pytest

from app.transform import filter_rows, rename_column, uppercase_column, lowercase_column


@pytest.fixture
def sample_df():
    return pd.DataFrame(
        [
            {
                "name": "Alice",
                "role": "Engineer",
                "department": "Tech",
                "company": "TechCorp",
            },
            {
                "name": "Bob",
                "role": "Manager",
                "department": "Sales",
                "company": "SalesCorp",
            },
            {
                "name": "Charlie",
                "role": "Engineer",
                "department": "Tech",
                "company": "TechCorp",
            },
        ]
    )


def test_filter_rows(sample_df):
    config = {"column": "role", "value": "Engineer"}
    result = filter_rows(sample_df, config)
    assert len(result) == 2
    assert set(result["name"]) == {"Alice", "Charlie"}


def test_rename_column(sample_df):
    config = {"old": "name", "new": "full_name"}
    result = rename_column(sample_df, config)
    assert "full_name" in result.columns
    assert "name" not in result.columns
    assert list(result["full_name"]) == ["Alice", "Bob", "Charlie"]


def test_uppercase_column(sample_df):
    config = {"column": "name"}
    result = uppercase_column(sample_df, config)
    assert list(result["name"]) == ["ALICE", "BOB", "CHARLIE"]


def test_lowercase_column(sample_df):
    config = {"column": "name"}
    result = lowercase_column(sample_df, config)
    assert list(result["name"]) == ["alice", "bob", "charlie"]
