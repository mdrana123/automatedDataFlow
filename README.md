Automatiserad data flow and test

## Köra tester
Installera beroenden :
pip install pandas sqlalchemy pytest

Kör sedan:```bash
pytest -q


## projektsöversikt
- `main.py` – ETL-funktion and load_csv_to_db
- `test_products.py` – pytest som skapar en temporär CSV och validerar inladdningen
- `log.log` – loggar från körningen
