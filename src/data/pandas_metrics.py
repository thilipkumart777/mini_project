from typing import Dict, Any
import pandas as pd


def compute_pricing_metrics(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["price_per_sqft"] = ((out["price_lakhs"] * 100000.0) / out["area_sqft"]).round(2)

    loc_avg = (
        out.groupby("locality", as_index=False)["price_per_sqft"]
        .mean()
        .rename(columns={"price_per_sqft": "locality_avg_ppsf"})
    )
    loc_avg["locality_avg_ppsf"] = loc_avg["locality_avg_ppsf"].round(2)

    for col in ("locality_avg_ppsf", "diff_vs_avg_pct"):
        if col in out.columns:
            out = out.drop(columns=[col])

    out = out.merge(loc_avg, on="locality", how="left")
    out["diff_vs_avg_pct"] = (
        ((out["price_per_sqft"] - out["locality_avg_ppsf"]) / out["locality_avg_ppsf"]) * 100.0
    ).round(2)
    return out


def summarize_by_locality(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("locality", as_index=False)
        .agg(
            listing_count=("listing_id", "count"),
            avg_price_lakhs=("price_lakhs", "mean"),
            avg_area_sqft=("area_sqft", "mean"),
            avg_price_per_sqft=("price_per_sqft", "mean"),
        )
        .round(2)
        .sort_values(by="avg_price_per_sqft", ascending=False)
    )


def filter_listings_pandas(df: pd.DataFrame, filters: Dict[str, Any]) -> pd.DataFrame:
    res = df.copy()

    locality = filters.get("locality")
    if locality and isinstance(locality, str) and locality.strip():
        res = res[res["locality"].str.lower().str.contains(locality.strip().lower(), na=False)]

    min_bhk = filters.get("min_bhk")
    if min_bhk is not None:
        res = res[res["bhk"] >= int(min_bhk)]

    max_bhk = filters.get("max_bhk")
    if max_bhk is not None:
        res = res[res["bhk"] <= int(max_bhk)]

    max_price = filters.get("max_price_lakhs")
    if max_price is not None:
        res = res[res["price_lakhs"] <= float(max_price)]

    min_area = filters.get("min_area_sqft")
    if min_area is not None:
        res = res[res["area_sqft"] >= int(min_area)]

    furnishing = filters.get("furnishing")
    if furnishing and isinstance(furnishing, str) and furnishing.strip():
        res = res[res["furnishing"].str.lower() == furnishing.strip().lower()]

    amenities = filters.get("required_amenities") or []
    if isinstance(amenities, list):
        for item in amenities:
            token = str(item).strip().lower()
            if token:
                res = res[res["amenities"].str.lower().str.contains(token, regex=False, na=False)]

    return res
