import streamlit as st
import pandas as pd
from src.settings import DEFAULT_CSV_PATH
from src.data.csv_loader import load_csv_from_upload, load_csv_from_disk
from src.data.pandas_metrics import compute_pricing_metrics, summarize_by_locality
from src.ai.listing_assistant import create_fact_checked_description, generate_locality_price_explanation
from src.ui.components import copy_description_button


def show_agent_portal() -> None:
    st.header("Real Estate Agent Workspace (Seller / Admin)")
    df: pd.DataFrame = st.session_state.listings_df

    tab1, tab2, tab3, tab4 = st.tabs([
        "1. CSV Upload & Preview",
        "2. Add Listing",
        "3. AI Description Copywriter",
        "4. Locality Averages (Pandas)",
    ])

    with tab1:
        st.subheader("Upload Property Listings CSV")
        st.caption(
            "Required columns: `listing_id`, `locality`, `bhk`, `area_sqft`, "
            "`price_lakhs`, `furnishing`, `amenities` (semicolon-separated)."
        )
        uploaded = st.file_uploader("Upload CSV file", type=["csv"], key="agent_csv_upload")
        c1, c2 = st.columns(2)
        with c1:
            if uploaded is not None:
                parsed, err = load_csv_from_upload(uploaded)
                if err:
                    st.error(f"CSV Validation Error: {err}")
                else:
                    st.session_state.listings_df = parsed
                    st.session_state.dataset_source = f"Uploaded: {uploaded.name}"
                    df = parsed
                    st.success(f"Loaded {len(parsed)} valid rows from '{uploaded.name}'.")
        with c2:
            if st.button("Reload Default Sample CSV"):
                sample_df, err = load_csv_from_disk(DEFAULT_CSV_PATH)
                if err is None:
                    st.session_state.listings_df = sample_df
                    st.session_state.dataset_source = "Sample CSV (data/property_listings.csv)"
                    df = sample_df
                    st.info("Restored default sample dataset.")

        if not df.empty:
            st.markdown(f"**Active Source:** `{st.session_state.dataset_source}` | **Rows:** `{len(df)}`")
            st.dataframe(df, use_container_width=True, height=340)

    with tab2:
        st.subheader("Add Single Property Row")
        with st.form("agent_add_row_form"):
            r1c1, r1c2, r1c3 = st.columns(3)
            lid = r1c1.text_input("Listing ID", value=f"PROP-{1001 + len(df)}")
            loc = r1c2.text_input("Locality", value="Adyar")
            bhk = r1c3.selectbox("BHK", [1, 2, 3, 4], index=1)

            r2c1, r2c2, r2c3 = st.columns(3)
            area = r2c1.number_input("Area (sq. ft.)", min_value=200, max_value=15000, value=1100)
            price = r2c2.number_input("Price (Lakhs)", min_value=5.0, max_value=5000.0, value=130.0, step=1.0)
            furn = r2c3.selectbox("Furnishing", ["Unfurnished", "Semi", "Full"], index=1)

            amen = st.text_input(
                "Amenities (semicolon-separated; leave empty for none)",
                value="Covered Parking;Lift;24x7 Security",
            )
            if st.form_submit_button("Save Listing", type="primary"):
                if not lid.strip() or not loc.strip():
                    st.error("Listing ID and Locality cannot be blank.")
                elif not df.empty and lid.strip() in df["listing_id"].values:
                    st.error(f"Listing ID '{lid.strip()}' already exists.")
                else:
                    new_entry = pd.DataFrame([{
                        "listing_id": lid.strip(),
                        "locality": loc.strip(),
                        "bhk": int(bhk),
                        "area_sqft": float(area),
                        "price_lakhs": float(price),
                        "furnishing": furn,
                        "amenities": amen.strip(),
                    }])
                    base_cols = ["listing_id", "locality", "bhk", "area_sqft", "price_lakhs", "furnishing", "amenities"]
                    combined = pd.concat([df[base_cols], new_entry], ignore_index=True) if not df.empty else new_entry
                    st.session_state.listings_df = compute_pricing_metrics(combined)
                    st.success(f"Added {lid.strip()} and updated Pandas locality averages.")
                    st.rerun()

    with tab3:
        st.subheader("70-Word Fact-Only Listing Description Generator")
        if df.empty:
            st.warning("Upload a valid CSV dataset first.")
        else:
            choices = [
                f"{r['listing_id']} | {int(r['bhk'])} BHK in {r['locality']} (₹{r['price_lakhs']}L)"
                for _, r in df.iterrows()
            ]
            selected = st.selectbox("Select Property", choices, key="agent_prop_picker")
            prop_id = selected.split(" | ")[0]
            row = df[df["listing_id"] == prop_id].iloc[0]

            with st.container(border=True):
                st.write(f"**ID:** `{row['listing_id']}` | **Locality:** {row['locality']} | **BHK:** {int(row['bhk'])} | **Area:** {int(row['area_sqft'])} sq.ft")
                st.write(f"**Price:** ₹{row['price_lakhs']} Lakhs (₹{row['price_per_sqft']}/sq.ft) | **Furnishing:** {row['furnishing']}")
                st.write(f"**Row Amenities:** `{row['amenities'] if str(row['amenities']).strip() else 'None'}`")

            if st.button("Generate Verified Description", type="primary", key="agent_generate_btn"):
                try:
                    with st.spinner("Generating & verifying description against row facts..."):
                        desc, is_valid, status_msg = create_fact_checked_description(row)
                        price_note = generate_locality_price_explanation(row)

                    if is_valid:
                        st.success(status_msg)
                        st.text_area("Verified Listing Description (~70 words)", value=desc, height=130)
                        copy_description_button(desc, uid=f"agent_{prop_id}")
                    else:
                        st.error(status_msg)
                        st.warning(f"Blocked Draft: {desc}")

                    st.info(f"**Locality Price Comparison:** {price_note}")
                except Exception as exc:
                    st.error(f"AI Error: {exc}")

    with tab4:
        st.subheader("Locality Pricing Averages (Computed via Pandas)")
        if not df.empty:
            st.dataframe(summarize_by_locality(df), use_container_width=True)
