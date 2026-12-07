import pandas as pd
from src.ai.fact_guardrail import verify_description_facts, check_responsible_ai_rules
from src.data.pandas_metrics import compute_pricing_metrics, filter_listings_pandas
from src.data.schema_validator import validate_property_dataframe


def test_rejects_unlisted_amenity():
    desc = "Bright 2 BHK home in Adyar with Lift and Swimming Pool."
    ok, invented = verify_description_facts(desc, "Lift;Covered Parking")
    assert not ok
    assert "swimming pool" in invented


def test_zero_amenity_edge_case():
    desc = "Well-planned 1 BHK apartment in Tambaram offering 600 sq. ft. of semi-furnished living space."
    ok, invented = verify_description_facts(desc, "")
    assert ok
    assert invented == []


def test_budget_below_all_listings():
    df = pd.DataFrame([{
        "listing_id": "PROP-1001",
        "locality": "Adyar",
        "bhk": 2,
        "area_sqft": 1000.0,
        "price_lakhs": 135.0,
        "furnishing": "Semi",
        "amenities": "Lift",
    }])
    df = compute_pricing_metrics(df)
    res = filter_listings_pandas(df, {"max_price_lakhs": 10.0})
    assert res.empty


def test_empty_csv_validation():
    ok, err = validate_property_dataframe(pd.DataFrame())
    assert not ok
    assert "empty" in err.lower()


def test_responsible_ai_guardrail():
    ok, _ = check_responsible_ai_rules("Buy now for guaranteed return and double your money!")
    assert not ok
