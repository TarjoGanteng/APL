"""
repository/real_repository.py
The RealProductRepository — makes direct calls to the database.
CatalogService must NEVER use this directly (must go through the Proxy).
"""

from entities.product import Product
from database.product_database import ProductDatabase
from repository.repository_interface import ProductRepositoryInterface


class RealProductRepository(ProductRepositoryInterface):
    """
    The "Real Subject" in the Proxy Pattern.
    Directly communicates with ProductDatabase (the data source).
    Access to this class from outside should only happen
    through ProductRepositoryProxy.
    """

    def __init__(self, db: ProductDatabase):
        self._db = db

    def find_all(self) -> list[Product]:
        """Fetch all products directly from the database."""
        return self._db.find_all()

    def find_by_id(self, product_id: str) -> Product | None:
        """Fetch a single product directly from the database."""
        return self._db.find_by_id(product_id)

    def update_stock(self, product_id: str, new_stock: int) -> bool:
        """Update stock directly in the database."""
        return self._db.update_stock(product_id, new_stock)
