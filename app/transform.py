from typing import Any, Dict

import pandas as pd

# Registry for transformation functions
TRANSFORM_REGISTRY = {}


def register_transform(name):
    def decorator(fn):
        TRANSFORM_REGISTRY[name] = fn
        return fn

    return decorator


# Example transformation: filter rows by column value
@register_transform("filter")
def filter_rows(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    column = config["column"]
    value = config["value"]
    return df[df[column] == value]


# Example transformation: rename a column
@register_transform("rename")
def rename_column(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    old = config["old"]
    new = config["new"]
    return df.rename(columns={old: new})


# Example transformation: uppercase a string column
@register_transform("uppercase")
def uppercase_column(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    column = config["column"]
    df[column] = df[column].str.upper()
    return df


# Example transformation: lowercase a string column
@register_transform("lowercase")
def lowercase_column(df: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
    column = config["column"]
    df[column] = df[column].str.lower()
    return df
