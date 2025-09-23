"""Utility helper for inspecting registered SQLAlchemy tables.

Purpose:
    Provide a quick overview of the tables and columns that have been
    registered on the shared SQLAlchemy metadata object.

Usage:
    python scripts/check_base_metadata.py

Key Sections:
    - main(): orchestrates metadata iteration and console output.
    - Column loop: prints column name, SQL type, and marks primary keys.
"""

from app.models import Base


def main() -> None:
    """Print all tables and their columns from the global metadata."""
    print("Tables registered in Base.metadata:\n")
    for table_name, table in Base.metadata.tables.items():
        print(f"- Table: {table_name}")
        for column in table.columns:
            primary_marker = " [PK]" if column.primary_key else ""
            print(f"   - {column.name} ({column.type}){primary_marker}")
        print()


if __name__ == "__main__":
    main()

