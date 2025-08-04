import pandas as pd
import pytest
from app.utils import validate_column_exists
from app.exceptions import InvalidPipelineFormat


def test_validate_column_exists():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    # Should not raise for existing column
    validate_column_exists(df, "a")
    # Should raise for missing column
    with pytest.raises(InvalidPipelineFormat) as exc_info:
        validate_column_exists(df, "c")
    assert "Column 'c' does not exist" in str(exc_info.value)
