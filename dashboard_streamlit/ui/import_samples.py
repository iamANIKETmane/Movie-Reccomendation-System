import streamlit as st
import pandas as pd
import numpy as npd
import uuid
from app.import_registry import import_registry
from dashboard_streamlit.api_client import fetch_table
from dashboard_streamlit.utils.convert_uuid import convert_uuid
from dashboard_streamlit.services.file_loader import load_file
from dashboard_streamlit.api_client import import_table_via_api
from dashboard_streamlit.utils.validate_and_correct_data import validate_and_correct_data
from dashboard_streamlit.utils.data_cleaning import (
    standardize_column_types,
    remove_json_incompatible,
    match_columns,
    review_matches,         
    manual_matching,
    apply_final_column_mapping,
    clean_and_prepare_for_preview,
    fill_in_missing_columns
)

def process_sample_import(user_df: pd.DataFrame):

    target_df = convert_uuid(fetch_table("samples"))
    if target_df.empty:
        st.warning("No reference data to match against.")
        return
    
    #get all fields in the current datase
    schema_class = import_registry["samples"]["schema"]
    all_schema_fields = list(schema_class.model_fields.keys())

    # Step 1: Standardize types
    user_df = standardize_column_types(user_df)

    # Step 2: Remove JSON-incompatible columns
    user_df = remove_json_incompatible(user_df)

    # Step 3: Attempt fuzzy matching
    target_columns = target_df.columns.tolist()
    corrected, unmatched = match_columns(user_df, target_columns)

    # Step 4: Display fuzzy match UI
    st.subheader("🔍 Review Matched Columns")
    user_choices = {}
    for orig, match in corrected.items():
        with st.expander(f"`{orig}` → `{match}`", expanded=True):
            choice = st.radio(
                f"Accept this match for `{orig}`?",
                ["", "Accept", "Reject"],
                key=f"fuzzy_{orig}"
            )
            user_choices[orig] = choice

    # Step 5: Finalize fuzzy matches
    final_matches, still_unmatched = review_matches(corrected, st.session_state)

    # Step 6: Handle manual matching
    st.subheader("❌ Unmatched Columns")
    manual_matches = {}
    unresolved = []
    skipped = []

    for col in still_unmatched:
        choice = st.selectbox(
            f"Map unmatched column '{col}' to:",
            options=[""] + ["none"] + target_columns,
            index=0,
            key=f"manual_{col}"
        )
        if choice == "none":
            st.info(f"'{col}' will be skipped.")
            skipped.append(col)
        elif choice:
            manual_matches[col] = choice
        else:
            st.warning(f"You must select a match for '{col}' to continue.")
            unresolved.append(col)

    if unresolved:
        st.warning("⏸ Please resolve all unmatched columns before continuing.")
        st.stop()

    # Step 7: Rename columns
    final_matches.update(manual_matches)
    if not final_matches:
        st.error("No valid column matches were confirmed. Aborting.")
        return
    user_df = apply_final_column_mapping(user_df, final_matches)

    #Step 8: check for fields named with _id suffix that are not UUID
    cleaned_df, valid_rows, invalid_rows, id_reassignments = validate_and_correct_data(
        "samples",
        user_df,
        auto_generate_uuids=True,
        skip_invalid=False  # or True, depending on user choice
        )
    
    # Collect all fields from the database that have not been filled during the import
    filled_fields = list(cleaned_df.columns)
    unfilled_fields = [f for f in all_schema_fields if f not in filled_fields]
    
    user_decisions = {}
    if id_reassignments:
        for item in id_reassignments:
            field_name = item["field_name"]
            example_value = item["example_value"]

            st.warning(f"Field `{field_name}` contains non-UUID data like `{example_value}`")

            choice = st.radio(
                f"What would you like to do with the data in `{field_name}`?",
                ("Assign to another field", "Delete it"),
                key=f"radio_{field_name}"
            )

            if choice == "Assign to another field":
                selected_name_field = st.selectbox(
                    f"Choose a destination field for `{field_name}` data:",
                    unfilled_fields,
                    key=f"select_{field_name}"
                )
                user_decisions[field_name] = {
                    "action": "reassign",
                    "target": selected_name_field
                }
            elif choice == "Delete it":
                user_decisions[field_name] = {
                    "action": "delete"
                }
        
        #print all fields that have been uploaded and the schema fields.
        #TODO make this a helper function
        st.write("Uploaded fields:", list(cleaned_df.columns))
        st.write("Schema fields:", all_schema_fields)
        
        if st.button("Apply Fixes and Continue"):
            for field_name, decision in user_decisions.items():
                if decision["action"] == "reassign":
                    target_field = decision["target"]
        
                    # Create the target field in df if missing
                    if target_field not in cleaned_df.columns:
                        cleaned_df[target_field] = None  # or pd.NA if you're using pandas>=1.0

                    # Move the values from the original *_id field into the target field
                    cleaned_df[target_field] = cleaned_df[target_field].combine_first(cleaned_df[field_name])

                    # Generate new UUIDs for the *_id field
                    cleaned_df[field_name] = [str(uuid.uuid4()) for _ in range(len(cleaned_df))]

                elif decision["action"] == "delete":
                    # Just clear out the *_id field or drop it if preferred
                    cleaned_df[field_name] = [str(uuid.uuid4()) for _ in range(len(cleaned_df))]  # or df.drop(columns=field_name)


    # Step 9: Final cleanup
    # Ensure all required fields exist and fill with defaults or None where
    # appropriate.  Then convert NaN/inf values to None to make the data JSON
    # serialisable.  Use a copy of cleaned_df so that the original is not
    # further mutated.
    preview_df = fill_in_missing_columns(cleaned_df.copy())
    preview_df = clean_and_prepare_for_preview(preview_df)

    # Step 10: Preview and confirm import
    st.subheader("📋 Final Preview Before Import")
    st.dataframe(preview_df)

    if st.button("Confirm Import"):
        samples_dict = preview_df.to_dict(orient="records")
        result = import_table_via_api("samples", samples_dict)
        if result.get("success"):
            st.success("✅ Import successful!")
        else:
            st.error(f"❌ Import failed: {result.get('error')}")

def render():
    st.header("📥 Import Sample Data")

    import_method = st.radio("Choose import method:", ["Upload File", "From URL"])
    file_source = None

    if import_method == "Upload File":
        uploaded_file = st.file_uploader("Upload a CSV or XLSX file", type=["csv", "xlsx"])
        if uploaded_file:
            file_source = uploaded_file

    elif import_method == "From URL":
        url = st.text_input("Enter direct URL to a CSV or XLSX file")
        if url:
            file_source = url

    if file_source:
        try:
            st.write("🔍 Attempting to load file...")
            df = load_file(file_source)
            st.write("✅ File loaded into DataFrame")
            st.success("✅ File loaded successfully!")
            st.dataframe(df)
            process_sample_import(df)
        except Exception as e:
            st.error(f"❌ Failed to load file: {e}")
            st.exception(e)

