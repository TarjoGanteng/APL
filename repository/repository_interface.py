"""
repository/repository_interface.py
Abstract interface (contract) that every product repository must implement.
"""

from abc import ABC, abstractmethod
from entities.product import Product


class ProductRepositoryInterface(ABC):
    """
    Abstract base class defining the contract for all
    product repository implementations (real and proxy).
    """

    @abstractmethod
    def find_all(self) -> list[Product]:
        """Return all products."""
        pass

    @abstractmethod
    def find_by_id(self, product_id: str) -> Product | None:
        """Find and return a product by its ID, or None."""
        pass

    @abstractmethod
    def update_stock(self, product_id: str, new_stock: int) -> bool:
        """Update the stock of a product. Returns True on success."""
        pass
