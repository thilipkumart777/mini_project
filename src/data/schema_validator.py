from typing import Tuple, Optional
import pandas as pd
from src.settings import REQUIRED_COLUMNS


def validate_property_dataframe(df: pd.DataFrame) -> Tuple[bool, Optional[str]]:
    if df is None or df.empty:
        return False, "The CSV file is empty. Please upload a dataset with property rows."

    df.columns = [str(col).strip().lower() for col in df.columns]
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        return (
            False,
            f"Missing required column(s): {', '.join(missing)}. "
            f"Expected: {', '.join(REQUIRED_COLUMNS)}."
        )

    for col in ("bhk", "area_sqft", "price_lakhs"):
        numeric_series = pd.to_numeric(df[col], errors="coerce")
        if numeric_series.isna().any():
            return False, f"Column '{col}' contains non-numeric or missing values."

    if (pd.to_numeric(df["area_sqft"]) <= 0).any():
        return False, "Column 'area_sqft' must be greater than zero for all rows."

    if (pd.to_numeric(df["price_lakhs"]) <= 0).any():
        return False, "Column 'price_lakhs' must be greater than zero for all rows."

    return True, None
