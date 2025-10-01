"""
Utility functions and helpers with lazy loading
"""

def get_csv_importer():
    """Ленивая загрузка CSV импортера"""
    from .csv_importer import (
        initialize_database_from_csv,
        import_products_from_csv,
        import_users_from_csv
    )
    return {
        "initialize_database_from_csv": initialize_database_from_csv,
        "import_products_from_csv": import_products_from_csv,
        "import_users_from_csv": import_users_from_csv
    }

def get_data_cleaner():
    """Ленивая загрузка очистителя данных"""
    from .data_cleaner import (
        delete_products_by_ids,
        delete_users_by_ids,
        clear_all_data
    )
    return {
        "delete_products_by_ids": delete_products_by_ids,
        "delete_users_by_ids": delete_users_by_ids,
        "clear_all_data": clear_all_data
    }

# Алиасы для часто используемых функций
def initialize_database_from_csv(db, csv_file_path="sample_products.csv"):
    return get_csv_importer()["initialize_database_from_csv"](db, csv_file_path)

def import_products_from_csv(db, csv_file_path):
    return get_csv_importer()["import_products_from_csv"](db, csv_file_path)

def delete_products_by_ids(db, product_ids):
    return get_data_cleaner()["delete_products_by_ids"](db, product_ids)

__all__ = [
    "get_csv_importer",
    "get_data_cleaner",
    "initialize_database_from_csv",
    "import_products_from_csv",
    "delete_products_by_ids"
]