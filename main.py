import logging
from typing import Optional, Tuple

import pandas as pd
from sqlalchemy import create_engine, text

logger = logging.getLogger("etl")
logger.setLevel(logging.INFO)
_handler = logging.FileHandler("log.log")
_formatter = logging.Formatter("[%(asctime)s][%(name)s][%(levelname)s] %(message)s")
_handler.setFormatter(_formatter)
if not any(isinstance(h, logging.FileHandler) for h in logger.handlers):
    logger.addHandler(_handler)


def _transform(df: pd.DataFrame) -> pd.DataFrame:
    """A tiny, example transform: strip column names, enforce dtypes if present."""
    df = df.copy()
    # Canonicalize column names
    df.columns = [c.strip() for c in df.columns]

    # Try to coerce common columns; ignore if missing
    if "id" in df.columns:
        df["id"] = pd.to_numeric(df["id"], errors="raise")
    if "price" in df.columns:
        df["price"] = pd.to_numeric(df["price"], errors="raise")
    if "name" in df.columns:
        df["name"] = df["name"].astype(str).str.strip()
    return df


def load_csv_to_db(csv_path: str, db_url: str, table_name: str = "products", if_exists: str = "replace") -> pd.DataFrame:
    """
    Extract: read a CSV
    Transform: light canonicalization
    Load: write to a SQL table
    Returns the DataFrame actually written.

    Parameters
    ----------
    csv_path : str
        Path to the CSV file to load.
    db_url : str
        SQLAlchemy URL (e.g., sqlite:///:memory: or sqlite:///local.db)
    table_name : str
        Destination table name.
    if_exists : str
        Behavior if the table exists (replace|append|fail)
    """
    logger.info("Starting load_csv_to_db", extra={})
    logger.info("Reading CSV from %s", csv_path)

    # Load CSV into DataFrame
    df = pd.read_csv(csv_path)

    # Transform
    df = _transform(df)

    # Create database engine
    logger.info("Connecting to DB: %s", db_url)
    engine = create_engine(db_url)

    # Load
    logger.info("Writing %d rows to table '%s' (if_exists=%s)", len(df), table_name, if_exists)
    df.to_sql(table_name, engine, if_exists=if_exists, index=False)

    # Read back to confirm insert
    result = pd.read_sql(text(f"SELECT * FROM {table_name}"), engine)

    logger.info("Loaded %d rows into '%s'", len(result), table_name)
    return result


if __name__ == "__main__":
    # Minimal CLI-esque runner for manual runs
    import argparse
    parser = argparse.ArgumentParser(description="Load a CSV of products into a database.")
    parser.add_argument("--csv", required=True, help="Path to input CSV")
    parser.add_argument("--db", required=True, help="SQLAlchemy DB URL, e.g., sqlite:///local.db")
    parser.add_argument("--table", default="products", help="Destination table name")
    parser.add_argument("--if-exists", default="replace", choices=["replace", "append", "fail"], help="Behavior if table exists")
    args = parser.parse_args()

    df = load_csv_to_db(args.csv, args.db, table_name=args.table, if_exists=args.if_exists)
    print(df.head().to_string(index=False))
