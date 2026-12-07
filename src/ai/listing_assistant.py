import json
from typing import Dict, Any, Tuple
import pandas as pd
from src.ai.groq_gateway import read_prompt_file, run_groq_completion
from src.ai.fact_guardrail import verify_description_facts, check_responsible_ai_rules


def parse_buyer_requirements_json(buyer_sentence: str) -> Dict[str, Any]:
    template = read_prompt_file("extract_filters.txt")
    prompt = f"{template}\nBuyer Sentence: \"{buyer_sentence.strip()}\""
    raw = run_groq_completion(prompt, temperature=0.0, max_tokens=220)

    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").replace("json", "", 1).strip()

    try:
        data = json.loads(cleaned)
        if not isinstance(data, dict):
            raise ValueError("Expected JSON object.")
        return data
    except json.JSONDecodeError as exc:
        raise ValueError(f"AI returned invalid JSON filters: {exc}")


def create_fact_checked_description(row: pd.Series) -> Tuple[str, bool, str]:
    template = read_prompt_file("generate_description.txt")
    raw_amenities = str(row.get("amenities", "")).strip()
    amenities_display = raw_amenities if raw_amenities else "None"

    prompt = template.format(
        listing_id=row["listing_id"],
        locality=row["locality"],
        bhk=int(row["bhk"]),
        area_sqft=int(row["area_sqft"]),
        price_lakhs=row["price_lakhs"],
        price_per_sqft=row["price_per_sqft"],
        furnishing=row["furnishing"],
        amenities=amenities_display,
    )

    last_output = ""
    invented_items = []
    for _ in range(2):
        desc = run_groq_completion(prompt, temperature=0.15, max_tokens=165)
        last_output = desc

        ok_facts, invented_items = verify_description_facts(desc, raw_amenities)
        ok_rai, rai_reason = check_responsible_ai_rules(desc)

        if ok_facts and ok_rai:
            return desc, True, "Verified: Description uses only listed row facts."
        if not ok_rai:
            return desc, False, f"Rejected by Responsible AI check: {rai_reason}"

        prompt += (
            f"\nCORRECTION: Remove {', '.join(invented_items)}. "
            f"Only mention: {amenities_display}."
        )

    return (
        last_output,
        False,
        f"Rejected: Description added unlisted features ({', '.join(invented_items)}).",
    )


def generate_locality_price_explanation(row: pd.Series) -> str:
    template = read_prompt_file("price_comparison.txt")
    diff = float(row["diff_vs_avg_pct"])
    if diff > 1.0:
        status = "ABOVE locality average"
    elif diff < -1.0:
        status = "BELOW locality average"
    else:
        status = "AT par with locality average"

    prompt = template.format(
        listing_id=row["listing_id"],
        locality=row["locality"],
        price_per_sqft=row["price_per_sqft"],
        locality_avg_ppsf=row["locality_avg_ppsf"],
        diff_pct=abs(diff),
        status=status,
    )
    explanation = run_groq_completion(prompt, temperature=0.1, max_tokens=140)
    ok_rai, _ = check_responsible_ai_rules(explanation)
    if not ok_rai:
        return (
            f"Listing {row['listing_id']} is priced {status} by {abs(diff):.2f}% "
            f"(Rs. {row['price_per_sqft']}/sq.ft vs locality average Rs. {row['locality_avg_ppsf']}/sq.ft)."
        )
    return explanation
