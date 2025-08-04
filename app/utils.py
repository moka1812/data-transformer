async def is_transform_enabled(redis, name: str) -> bool:
    """Returns True if enabled or not set, False if explicitly disabled in Redis."""
    key = f"transform:enabled:{name}"
    value = await redis.get(key)
    return value != "0"


def validate_column_exists(df, column: str):
    if column not in df.columns:
        from app.exceptions import InvalidPipelineFormat

        raise InvalidPipelineFormat(f"Column '{column}' does not exist in the CSV.")
