import streamlit as st
import pandas as pd
from st_aggrid import AgGrid, GridOptionsBuilder
from pydantic import ValidationError
import requests
from app.import_registry import import_registry
from dashboard_streamlit.api_client import import_table_via_api

TABLE = "samples"


def get_sample_schema():
    schema_class = import_registry[TABLE]["schema"]
    schema_fields = schema_class.model_fields
    return schema_class, schema_fields

def get_initial_sample_data(num_rows, schema_fields):
    def blank_row():
        return {field_name: "" for field_name in schema_fields}
    return pd.DataFrame([blank_row() for _ in range(num_rows)])

def render_editable_grid(dataframe):
    gb = GridOptionsBuilder.from_dataframe(dataframe)
    gb.configure_default_column(editable=True, resizable=True, wrapText=True, autoHeight=True)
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

def render():
    st.header("📝 Manually Add Samples")

    # Load schema and fields
    schema_class, schema_fields = get_sample_schema()

    # User input for number of rows
    num_rows = st.number_input("How many new samples?", min_value=1, max_value=100, value=5)

    # Initial blank data
    initial_data = get_initial_sample_data(num_rows, schema_fields)

    # Render editable table
    edited_rows = render_editable_grid(initial_data)

    # Validate user input
    valid_rows, invalid_rows = validate_rows(edited_rows, schema_class)

    # Feedback on validation
    if invalid_rows:
        st.warning(f"⚠️ {len(invalid_rows)} row(s) have validation errors.")
        for i, err in invalid_rows.items():
            st.text(f"Row {i + 1}: {err}")

    # Submission button
    if st.button("✅ Submit Valid Rows"):
        if valid_rows:
            # Replace with your own backend submission function
            import_table_via_api("samples", valid_rows)
            st.success(f"Submitted {len(valid_rows)} valid sample(s).")
        else:
            st.error("❌ No valid rows to submit.")
