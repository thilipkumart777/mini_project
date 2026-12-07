# PropWise — Real Estate Listing Assistant (AI-26)

A modular **Python + Streamlit + Pandas + Groq API** web application with separate workspaces for **Real Estate Agents (Sellers / Admins)** and **Property Buyers (Customers)**.

## 1. Problem & Dataset Source
- **Problem:** Real estate agents need accurate, fact-grounded property descriptions without manual drafting, while buyers need natural-language search and transparent price-per-sq.-ft. comparisons against locality averages.
- **Dataset:** `data/property_listings.csv` (95 synthetic residential property rows generated via `generate_data.py` with `listing_id`, `locality`, `bhk`, `area_sqft`, `price_lakhs`, `furnishing`, and semicolon-separated `amenities`).

## 2. AI Workflow & Model Used
- **Model:** `openai/gpt-oss-20b` via **Groq API** (with automatic fallback to `llama-3.3-70b-versatile`).
- **Pipeline:** JSON Requirement Extraction -> Deterministic Pandas Filtering & Metrics -> Fact-Only Description & Price Comparison -> Post-Generation Amenity & Responsible AI Guardrail.

## 3. Test Results & Prompt Improvement
- Tested 12 scenarios in `test-log.md` (including zero-amenity listings and budgets below all listings).
- Tightened `prompts/generate_description.txt` to forbid mentioning amenities when a row's `amenities` value is `None`, achieving 100% pass on sparse rows.

## 4. Responsible AI Checks
- Blocks speculative investment/ROI promises and discriminatory wording.
- Uses purely synthetic property records with zero personal data.

## 5. How to Run in VS Code & Deploy
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```
- **Live App Link:**[ _Add your Streamlit Community Cloud URL after deploying._](https://miniproject-t7wshdwaafuzhp4ue8nnpl.streamlit.app/)
