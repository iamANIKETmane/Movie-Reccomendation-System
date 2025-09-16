"""Streamlit page component for the Add Samples workflow.

Purpose:
    Render the interactive UI that guides users through the Add Samples process.

Usage:
    from dashboard_streamlit.ui import add_samples
    add_samples.render()

Key Sections:
    - render(): constructs the Streamlit layout and triggers supporting services.
"""
import streamlit as st
import pandas as pd
from st_aggrid import AgGrid, GridOptionsBuilder
from pydantic import ValidationError
import requests
from app.import_registry import import_registry
from dashboard_streamlit.api_client import import_table_via_api, api_get
from uuid import UUID
from fastapi import APIRouter, Depends
from uuid import uuid4


TABLE = "samples"
#TODO need to grab these from the different data tables
DROPDOWN_FIELDS = [
    "sample_type", "study", "storage_media", "temperature",
    "project_name", "location"
]

def get_existing_values(field_name: str) -> list:
    """
    Retrieve distinct values for a given field from the samples table using
    the API.  The backend exposes this under `/samples/distinct/{table}/{field}`.
    If the API call fails or returns None, an empty list is returned to avoid
    errors when constructing dropdown options.
    """
    result = api_get(f"/samples/distinct/{TABLE}/{field_name}")
    return result if isinstance(result, list) else []


def get_sample_schema():
    schema_class = import_registry[TABLE]["schema"]
    schema_fields = schema_class.model_fields

    # Identify UUID fields
    uuid_fields = [
        name for name, field in schema_fields.items()
        if field.annotation == UUID or getattr(field.annotation, '__origin__', None) == UUID
    ]

    return schema_class, schema_fields, uuid_fields

def get_initial_sample_data(num_rows, schema_fields):
    def blank_row():
        return {field_name: "" for field_name in schema_fields}
    return pd.DataFrame([blank_row() for _ in range(num_rows)])

def render_editable_grid(dataframe):
    gb = GridOptionsBuilder.from_dataframe(dataframe)
    gb.configure_default_column(editable=True, resizable=True, wrapText=True, autoHeight=True)

    for col in dataframe.columns:
        if col in DROPDOWN_FIELDS:
            options = ["new"] + get_existing_values(col)
            gb.configure_column(
                col,
                editable=True,
                cellEditor="agSelectCellEditor",
                cellEditorParams={"values": options},
            )

    grid_options = gb.build()

    grid_response = AgGrid(
        dataframe,
        gridOptions=grid_options,
        update_mode="MANUAL",
        fit_columns_on_grid_load=True,
        allow_unsafe_jscode=True,
        height=300,
        width='100%',
        editable=True
    )
    return grid_response["data"].to_dict(orient="records")

def validate_rows(rows, schema_class):
    valid_rows = []
    invalid_rows = {}
    for idx, row in enumerate(rows):
        try:
            record = schema_class(**row)
            valid_rows.append(record.model_dump())
        except ValidationError as e:
            invalid_rows[idx] = e.errors()
    return valid_rows, invalid_rows

def blank_row(schema_fields, uuid_fields):
    return {
        field: (str(uuid4()) if field in uuid_fields else None)
        for field in schema_fields
    }

def render():
    st.header("Manually Add Samples")

    # Load schema info
    schema_class, schema_fields, uuid_fields = get_sample_schema()

    # Initialize state
    if "manual_entry_data" not in st.session_state:
        st.session_state.manual_entry_data = [blank_row(schema_fields, uuid_fields)]
    if "manual_entry_errors" not in st.session_state:
        st.session_state.manual_entry_errors = {}

    # Editable grid
    data_df = pd.DataFrame(st.session_state.manual_entry_data)
    edited_rows = render_editable_grid(data_df)
    st.session_state.manual_entry_data = edited_rows

    # Add Row button logic
    if st.button("Add Row Add Row"):
        last_row_idx = len(edited_rows) - 1
        last_row_data = edited_rows[last_row_idx]

        try:
            schema_class.model_validate(last_row_data)
            st.session_state.manual_entry_errors.pop(last_row_idx, None)
            st.session_state.manual_entry_data.append(blank_row(schema_fields, uuid_fields))
        except ValidationError as e:
            st.session_state.manual_entry_errors[last_row_idx] = str(e)
            st.warning(f"Warning: Row {last_row_idx + 1} is invalid. Fix errors before adding a new row.")

    # Show errors below table
    for idx, err in st.session_state.manual_entry_errors.items():
        st.error(f"Row {idx + 1}: {err}")

    # Submit logic
    if st.button("Submit Valid Rows"):
        valid_rows: list[dict] = []
        # Reset any previous validation errors
        st.session_state.manual_entry_errors = {}

        # Validate each row using the schema.  If a row fails
        # validation, record the error message keyed by its index.
        for i, row in enumerate(st.session_state.manual_entry_data):
            try:
                schema_class.model_validate(row)
                valid_rows.append(row)
            except ValidationError as e:
                st.session_state.manual_entry_errors[i] = str(e)

        if valid_rows:
            # Persist the records to the backend API.  Wrap the call in
            # a try/except so that network issues or API errors are
            # surfaced to the user.
            api_result = import_table_via_api(TABLE, valid_rows)
            if api_result.get("success"):
                st.success(f"Submitted {len(valid_rows)} valid row(s).")
                # Reset the form to a single blank row
                st.session_state.manual_entry_data = [blank_row(schema_fields, uuid_fields)]
            else:
                st.error(f"Error: Failed to submit rows: {api_result.get('error')}")
        else:
            st.error("Error: No valid rows to submit.")











