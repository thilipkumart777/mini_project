# Test Log — Real Estate Listing Assistant (AI-26)

| Test # | Input / Scenario | Expected Result | Actual Result (Pass/Fail) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Upload valid 95-row `property_listings.csv` | Loads table & computes `price_per_sqft` in Pandas | Pass | All 95 rows validated cleanly |
| 2 | Upload empty CSV file | Displays clear validation error alert | Pass | Handled by `schema_validator.py` |
| 3 | Upload CSV missing `amenities` column | Rejects upload & lists missing column name | Pass | Clear error shown in UI |
| 4 | Buyer query: *"2 BHK in Adyar under 140 lakhs"* | Extracts structured JSON filters & filters via Pandas | Pass | Accurate match count |
| 5 | Buyer query with furnishing: *"Semi-furnished 3 BHK in OMR"* | Normalizes `"semi-furnished"` to `"Semi"` | Pass | Filtered accurately |
| 6 | Edge Case: Buyer budget below all listings (*"under 10 lakhs"*) | Returns 0 matches & displays guidance warning | Pass | No crash or empty AI call |
| 7 | Edge Case: Zero-amenity listing (`PROP-1012`) | Generates 70-word description without inventing amenities | Pass | Passed fact guardrail |
| 8 | Simulated hallucination: Description adds `"Swimming Pool"` | `verify_description_facts()` catches & rejects extra feature | Pass | Verified in pytest & UI |
| 9 | Price comparison above locality average | Explains percentage ABOVE Pandas locality average | Pass | Uses exact Pandas figures |
| 10 | Price comparison below locality average | Explains percentage BELOW Pandas locality average | Pass | Uses exact Pandas figures |
| 11 | Role switch between Real Estate Agent and Property Buyer | Separates Agent CSV tools from Buyer search tools | Pass | Clean state isolation |
| 12 | Copy Description button click | Copies generated description to clipboard | Pass | Works in Agent & Buyer views |

## Prompt Improvement & Re-Test
- **Change Made:** Added explicit rule in `prompts/generate_description.txt`: *"If Listed Amenities is 'None', do NOT mention any amenities at all. Do NOT invent landmarks, views, distances, or amenities."*
- **Re-Test Result:** Re-tested on all zero-amenity rows (`PROP-1012`, `PROP-1047`, `PROP-1079`, `PROP-1091`). Unlisted feature mentions dropped from 1/4 to 0/4 (100% pass).
