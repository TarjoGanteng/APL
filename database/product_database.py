"""
database/product_database.py
Simulates a real database using in-memory data.
No MySQL or external database is needed — data is stored as Python objects.
"""

from entities.product import Product


class ProductDatabase:
    """
    Simulates a product database using in-memory dummy data.
    This represents the real data source that the Proxy Pattern
    will guard against direct access.
    """

    def __init__(self):
        # Simulated in-memory "database" rows
        self._data: dict[str, Product] = {
            "P001": Product("P001", "Laptop Gaming ROG",       18_500_000, 10),
            "P002": Product("P002", "Mechanical Keyboard",      850_000,   25),
            "P003": Product("P003", "Wireless Mouse Logitech",  450_000,   50),
            "P004": Product("P004", "Monitor 24 Inch IPS",    2_750_000,   8),
        }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def find_all(self) -> list[Product]:
        """Simulate SELECT * FROM products."""
        print("  [DATABASE] Executing: SELECT * FROM products")
        return list(self._data.values())

    def find_by_id(self, product_id: str) -> Product | None:
        """Simulate SELECT * FROM products WHERE id = ?"""
        print(f"  [DATABASE] Executing: SELECT * FROM products WHERE id='{product_id}'")
        return self._data.get(product_id)

    def update_stock(self, product_id: str, new_stock: int) -> bool:
        """Simulate UPDATE products SET stock = ? WHERE id = ?"""
        if product_id in self._data:
            self._data[product_id].stock = new_stock
            print(
                f"  [DATABASE] Executing: UPDATE products SET stock={new_stock} "
                f"WHERE id='{product_id}'"
            )
            return True
        return False
