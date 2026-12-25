import pandas as pd
from pandas.api.types import is_bool_dtype, is_numeric_dtype


def is_numeric(series: pd.Series) -> bool:
    return is_numeric_dtype(series) and not is_bool_dtype(series)


def sort_df(df: pd.DataFrame, column: str | None, ascending: bool = True) -> pd.DataFrame:
    if not column or column not in df.columns:
        return df
    return df.sort_values(column, ascending=ascending, kind="stable", na_position="last")


def filter_numeric_range(df: pd.DataFrame, column: str, low: float, high: float) -> pd.DataFrame:
    return df[df[column].between(low, high)]


def filter_text_contains(df: pd.DataFrame, column: str, text: str) -> pd.DataFrame:
    if not text:
        return df
    return df[df[column].astype(str).str.contains(text, case=False, regex=False, na=False)]


def filter_in(df: pd.DataFrame, column: str, values: list) -> pd.DataFrame:
    if not values:
        return df
    return df[df[column].isin(values)]


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")
