# Mini ETL (Automatiserad data flow) med test

Det här är ett minimalt ETL-flöde:
1. **Extract**: läs CSV
2. **Transform**: lätta normaliseringar (kolumnnamn, dtypes)
3. **Load**: skriv till SQLite (eller valfri databas via SQLAlchemy)

## Köra manuellt
```bash
python main.py --csv data/products.csv --db sqlite:///local.db --table products --if-exists replace
```

## Köra tester
Installera beroenden (exempel):
```bash
pip install pandas sqlalchemy pytest
```

Kör sedan:
```bash
pytest -q
```

## Filöversikt
- `main.py` – ETL-funktion (`load_csv_to_db`) + enkel CLI
- `test_products.py` – pytest som skapar en temporär CSV och validerar inladdningen
- `log.log` – loggar från körningen
