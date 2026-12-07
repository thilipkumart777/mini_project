# Prompts — Real Estate Listing Assistant (AI-26)

1. `prompts/extract_filters.txt` — Converts buyer plain-English requirements into JSON filters (`locality`, `min_bhk`, `max_bhk`, `max_price_lakhs`, `min_area_sqft`, `furnishing`, `required_amenities`).
2. `prompts/generate_description.txt` — Generates a ~70-word listing description strictly from the selected row's facts and semicolon-separated amenities.
3. `prompts/price_comparison.txt` — Explains whether a listing's Pandas price per sq. ft. is above, below, or at the locality average without speculative return claims.
