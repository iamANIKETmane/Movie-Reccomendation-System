from app.models import Base

print("✅ Tables registered in Base.metadata:\n")
for table_name, table in Base.metadata.tables.items():
    print(f"🗂  Table: {table_name}")
    for column in table.columns:
        print(f"   - {column.name} ({column.type}){' [PK]' if column.primary_key else ''}")
    print()