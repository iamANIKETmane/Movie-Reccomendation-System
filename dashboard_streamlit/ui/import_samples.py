"""Streamlit page component for the Import Samples workflow.

Purpose:
    Render the interactive UI that guides users through the Import Samples process.

Usage:
    from dashboard_streamlit.ui import import_samples
    import_samples.render()

Key Sections:
    - render(): constructs the Streamlit layout and triggers supporting services.
"""
from collections import Counter

import streamlit as st
import pandas as pd
import numpy as npd
import uuid
from app.import_registry import import_registry
from app.utils.uuid_helpers import stringify_uuids_in_df
from dashboard_streamlit.api_client import fetch_table
from dashboard_streamlit.utils.convert_uuid import convert_uuid
from dashboard_streamlit.services.file_loader import load_file
from dashboard_streamlit.api_client import import_table_via_api
from dashboard_streamlit.utils.validate_and_correct_data import validate_and_correct_data
from dashboard_streamlit.utils.data_cleaning import (
    standardize_column_types,
    match_columns,
    review_matches,         
    apply_final_column_mapping,
    clean_and_prepare_for_preview,
    fill_in_missing_columns,
    ensure_schema_types
)

def process_sample_import(user_df: pd.DataFrame):
    target_df = convert_uuid(fetch_table("samples"))
    if target_df.empty:
        st.warning("No reference data to match against.")
        return

    schema_class = import_registry["samples"]["schema"]
    all_schema_fields = list(schema_class.model_fields.keys())

    user_df = standardize_column_types(user_df)
    target_columns = target_df.columns.tolist()
    corrected, unmatched = match_columns(user_df, target_columns)

    auto_matches = {
        upload_col: target_col
        for upload_col, target_col in corrected.items()
        if upload_col.lower() == target_col.lower()
    }
    fuzzy_matches = {
        upload_col: target_col
        for upload_col, target_col in corrected.items()
        if upload_col.lower() != target_col.lower()
    }

    final_matches = dict(auto_matches)
    pending_columns = list(unmatched)

    if auto_matches:
        st.success(
            "Exact column matches detected and accepted automatically: "
            f"{', '.join(sorted(auto_matches.values()))}."
        )

    if fuzzy_matches:
        st.subheader("Review Suggested Column Matches")
        for orig, match in fuzzy_matches.items():
            with st.expander(f"`{orig}` -> `{match}`", expanded=True):
                st.radio(
                    f"Accept this match for `{orig}`?",
                    ["", "Accept", "Reject"],
                    key=f"fuzzy_{orig}"
                )

        reviewed_matches, rejected = review_matches(fuzzy_matches, st.session_state)
        final_matches.update(reviewed_matches)
        pending_columns.extend(rejected)

    pending_columns = list(dict.fromkeys(pending_columns))

    manual_matches = {}
    skipped = []

    if pending_columns:
        st.subheader("Resolve Unmatched Columns")
        for col in pending_columns:
            choice = st.selectbox(
                f"Map uploaded column '{col}' to:",
                options=[""] + ["Skip this column"] + target_columns,
                key=f"map_{col}"
            )
            if choice == "Skip this column":
                st.info(f"'{col}' will be excluded from import.")
                skipped.append(col)
            elif choice:
                manual_matches[col] = choice
            else:
                st.warning(f"Please resolve column '{col}' to continue.")
                st.stop()

    final_matches.update(manual_matches)

    duplicate_targets = [col for col, count in Counter(final_matches.values()).items() if count > 1]
    if duplicate_targets:
        st.info(
            "Multiple uploaded columns map to the same field. Their values will be "
            "merged into the canonical column(s): "
            f"{', '.join(sorted(duplicate_targets))}."
        )

    if not final_matches:
        st.error("No valid column mappings confirmed. Aborting import.")
        st.stop()
    user_df = apply_final_column_mapping(user_df, final_matches)
    user_df = ensure_schema_types(user_df, schema_class)

    # Validate
    cleaned_df, valid_rows, invalid_rows, id_field_reassignment_suggestions, alternate_field_suggestions, missing_fields = validate_and_correct_data(
        table_name="samples",
        df=user_df,
        auto_generate_uuids=True,
        skip_invalid=False
    )

    # Step 1: Reassign non-UUID *_id fields first
    st.subheader("Refresh Reassign Non-UUID ID Fields")
    uuid_field_reassignments = {}

    if id_field_reassignment_suggestions:
        st.markdown(
            "Some `_id` fields contain names instead of UUIDs. "
            "You can reassign these values to another column before replacing them with a generated UUID."
        )

        for item in id_field_reassignment_suggestions:
            field = item["field_name"]
            example = item["example_value"]

            st.warning(f"`{field}` contains non-UUID data like `{example}`.")

            reassignment_target = st.selectbox(
                f"Move values from `{field}` to:",
                options=[""] + [f for f in all_schema_fields if f != field],
                key=f"uuid_fix_{field}"
            )

            if reassignment_target:
                uuid_field_reassignments[field] = reassignment_target

    if uuid_field_reassignments and st.button("Success: Apply UUID Fixes"):
        for field, target in uuid_field_reassignments.items():
            if target not in cleaned_df.columns:
                cleaned_df[target] = None
            cleaned_df[target] = cleaned_df[target].combine_first(cleaned_df[field])
            cleaned_df[field] = [str(uuid.uuid4()) for _ in range(len(cleaned_df))]

    # Step 2: Warn and flag missing required fields
    requires_staging = False
    if missing_fields:
        st.subheader("Warning: Missing Required Fields")
        st.warning(
            "The following required fields were not matched or provided:\n\n"
            f"{', '.join(missing_fields)}\n\n"
            "Default values will be used for these fields. "
            "**The imported records will be staged and not integrated into the database until these values are corrected.**"
        )
        requires_staging = True  # This flag can be used later to track staged vs approved imports

    # Final cleanup and preview
    st.subheader("Final Data Cleanup Final Data Cleanup")
    preview_df = fill_in_missing_columns(cleaned_df.copy())
    preview_df = clean_and_prepare_for_preview(preview_df)
    preview_df = stringify_uuids_in_df(preview_df)  # <-  UUID safety

    st.subheader("Final Preview")
    st.dataframe(preview_df)

    if requires_staging:
        st.warning("Cannot Cannot commit import: Required fields were missing and filled with default values. Please correct them before importing.")
        st.button("Confirm Import", disabled=True)
    else:
        if st.button("Confirm Import"):
            samples_dict = preview_df.to_dict(orient="records")
            result = import_table_via_api("samples", samples_dict)
            if result.get("success"):
                imported = result.get("success_count", len(samples_dict))
                st.success(f"Imported {imported} row(s) successfully.")
            else:
                imported = result.get("success_count", 0)
                failed = result.get("failure_count", len(samples_dict) - imported)
                if imported:
                    st.warning(
                        f"Imported {imported} row(s), but {failed} row(s) failed validation."
                    )
                else:
                    st.error("Import failed: no rows were inserted.")

                errors = result.get("error")
                if isinstance(errors, list):
                    for idx, failure in enumerate(errors, start=1):
                        st.error(
                            f"Row import failed ({idx}/{failed}) - "
                            f"status: {failure.get('status')}")
                        detail = failure.get("error")
                        if detail:
                            if isinstance(detail, (dict, list)):
                                st.json(detail)
                            else:
                                st.code(str(detail))
                elif errors:
                    if isinstance(errors, (dict, list)):
                        st.json(errors)
                    else:
                        st.error(errors)


def render():
    st.header("Download Import Sample Data")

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
            st.write("Attempting to load file...")
            df = load_file(file_source)
            st.write("Success: File loaded into DataFrame")
            st.success("Success: File loaded successfully!")
            st.dataframe(df)
            process_sample_import(df)
        except Exception as e:
            st.error(f"Error: Failed to load file: {e}")
            st.exception(e)










