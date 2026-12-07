import streamlit as st
import pandas as pd
from src.ai.listing_assistant import (
    parse_buyer_requirements_json,
    create_fact_checked_description,
    generate_locality_price_explanation,
)
from src.data.pandas_metrics import filter_listings_pandas
from src.ui.components import property_listing_card, copy_description_button


def show_buyer_portal() -> None:
    st.header("Property Buyer Workspace (Customer)")
    df: pd.DataFrame = st.session_state.listings_df

    if df.empty:
        st.error("No property listings loaded. Switch to Real Estate Agent to upload a CSV.")
        return

    if "extracted_filters" not in st.session_state:
        st.session_state.extracted_filters = {}

    with st.container(border=True):
        st.subheader("Describe Your Home Requirements")
        query = st.text_input(
            "Enter what you are looking for in plain English:",
            placeholder="e.g., 2 BHK in Adyar under 140 lakhs with Lift and Covered Parking",
        )
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Extract Filters & Search", type="primary"):
                if not query.strip():
                    st.warning("Please type your requirements first.")
                else:
                    try:
                        with st.spinner("Extracting JSON filters via Groq AI..."):
                            st.session_state.extracted_filters = parse_buyer_requirements_json(query)
                    except Exception as exc:
                        st.error(f"Filter Extraction Error: {exc}")
        with c2:
            if st.button("Reset Filters"):
                st.session_state.extracted_filters = {}
                st.rerun()

        if st.session_state.extracted_filters:
            st.caption("Extracted JSON Filters (editable in sidebar, applied via Pandas):")
            st.json(st.session_state.extracted_filters)

    with st.sidebar:
        st.subheader("Refine Search Filters")
        ai_f = st.session_state.extracted_filters
        localities = ["All"] + sorted(df["locality"].unique().tolist())
        default_loc_idx = 0
        if ai_f.get("locality"):
            for i, loc_name in enumerate(localities):
                if ai_f["locality"].lower() in loc_name.lower():
                    default_loc_idx = i
                    break

        sel_loc = st.selectbox("Locality", localities, index=default_loc_idx)
        max_dataset_price = float(max(df["price_lakhs"].max(), 50.0))
        default_budget = float(ai_f["max_price_lakhs"]) if ai_f.get("max_price_lakhs") is not None else max_dataset_price
        default_budget = min(max(default_budget, 5.0), max_dataset_price)

        max_budget = st.slider(
            "Max Budget (Lakhs)",
            min_value=5.0,
            max_value=max_dataset_price,
            value=default_budget,
            step=5.0,
        )
        sel_bhk = st.multiselect("BHK", sorted(df["bhk"].unique().tolist()), default=[])
        sel_furn = st.selectbox("Furnishing", ["All", "Unfurnished", "Semi", "Full"])

    active_filters = dict(st.session_state.extracted_filters)
    if sel_loc != "All":
        active_filters["locality"] = sel_loc
    active_filters["max_price_lakhs"] = max_budget
    if sel_furn != "All":
        active_filters["furnishing"] = sel_furn

    filtered_df = filter_listings_pandas(df, active_filters)
    if sel_bhk:
        filtered_df = filtered_df[filtered_df["bhk"].isin(sel_bhk)]

    st.subheader(f"Filtered Property Listings ({len(filtered_df)} matches)")

    if filtered_df.empty:
        st.warning(
            "No properties match your current budget or filter criteria. "
            "Try raising your budget or resetting filters."
        )
        return

    for _, row in filtered_df.head(15).iterrows():
        property_listing_card(row)

    if len(filtered_df) > 15:
        st.info(f"Displaying top 15 of {len(filtered_df)} matching properties.")

    st.divider()
    st.subheader("Property Description & Locality Price Check")
    options = [
        f"{r['listing_id']} | {int(r['bhk'])} BHK in {r['locality']} (₹{r['price_lakhs']}L)"
        for _, r in filtered_df.iterrows()
    ]
    chosen = st.selectbox("Select a property to inspect", options, key="buyer_inspect_select")
    chosen_id = chosen.split(" | ")[0]
    chosen_row = filtered_df[filtered_df["listing_id"] == chosen_id].iloc[0]

    if st.button("Generate Fact-Checked Description & Price Check", type="primary", key="buyer_inspect_btn"):
        try:
            with st.spinner("Analyzing price vs locality average & verifying facts..."):
                price_explanation = generate_locality_price_explanation(chosen_row)
                desc, is_ok, msg = create_fact_checked_description(chosen_row)

            st.info(f"**Locality Price Benchmark:** {price_explanation}")
            if is_ok:
                st.text_area("Verified Property Description", value=desc, height=125)
                copy_description_button(desc, uid=f"buyer_{chosen_id}")
            else:
                st.error(msg)
        except Exception as exc:
            st.error(f"AI Error: {exc}")
