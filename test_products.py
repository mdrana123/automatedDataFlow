import pandas as pd
import pytest
from sqlalchemy import create_engine, text
from main import load_csv_to_db

@pytest.fixture
def in_memory_db_url():
    return "sqlite:///:memory:"

def test_insert_products(tmp_path, in_memory_db_url):
    # Arrange: a temporary CSV
    csv_path = tmp_path / "products.csv"
    test_data = pd.DataFrame({
        "id": [1, 2],
        "name": ["Widget", "Gadget"],
        "price": [9.99, 19.99],
    })
    test_data.to_csv(csv_path, index=False)

    # Act: run the loader
    result = load_csv_to_db(str(csv_path), db_url=in_memory_db_url, table_name="products", if_exists="replace")

    # Assert: same rows back, same columns, same dtypes (best-effort for SQLite)
    assert len(result) == 2
    assert set(result.columns) == {"id", "name", "price"}
    # Order-insensitive equality
    assert result.sort_values("id").reset_index(drop=True).equals(test_data.sort_values("id").reset_index(drop=True))
