
from src.ingest_weather import ingest_once, ensure_indexes
from src.ingest_pg import write_clean_to_pg

if __name__ == "__main__":
    ensure_indexes()
    ingest_once()
    write_clean_to_pg(table_name="cleaned_weather")
