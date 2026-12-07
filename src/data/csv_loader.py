from typing import Tuple, Optional
import pandas as pd
from src.data.schema_validator import validate_property_dataframe
from src.data.pandas_metrics import compute_pricing_metrics


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    clean = df.copy()
    clean.columns = [str(c).strip().lower() for c in clean.columns]
    clean["listing_id"] = clean["listing_id"].astype(str).str.strip()
    clean["locality"] = clean["locality"].astype(str).str.strip()
    clean["bhk"] = pd.to_numeric(clean["bhk"]).astype(int)
    clean["area_sqft"] = pd.to_numeric(clean["area_sqft"]).astype(float)
    clean["price_lakhs"] = pd.to_numeric(clean["price_lakhs"]).astype(float)
    clean["furnishing"] = clean["furnishing"].fillna("Unfurnished").astype(str).str.strip()
    clean["amenities"] = clean["amenities"].fillna("").astype(str).str.strip()
    return compute_pricing_metrics(clean)


def load_csv_from_disk(filepath: str) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    try:
        raw = pd.read_csv(filepath)
    except FileNotFoundError:
        return None, f"CSV file not found at '{filepath}'."
    except Exception as exc:
        return None, f"Unable to read CSV file: {exc}"

    valid, err = validate_property_dataframe(raw)
    if not valid:
        return None, err
    return normalize_dataframe(raw), None


def load_csv_from_upload(uploaded_file) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    if uploaded_file is None:
        return None, "No CSV file selected."
    try:
        raw = pd.read_csv(uploaded_file)
    except pd.errors.EmptyDataError:
        return None, "The uploaded CSV file is completely empty."
    except Exception as exc:
        return None, f"Invalid CSV format: {exc}"

    valid, err = validate_property_dataframe(raw)
    if not valid:
        return None, err
    return normalize_dataframe(raw), None
