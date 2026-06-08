"""
services/catalog_service.py

Catalog Domain Service (ADR-002).
Handles all product catalog operations.
ONLY interacts with ProductRepositoryProxy — never with the database directly.
"""

from entities.product import Product
from repository.product_repository_proxy import ProductRepositoryProxy


class CatalogService:
    """
    Catalog Service — part of the Catalog Domain.

    ADR-002: Catalog Service is separated from Checkout Service.
    ADR-003: All data access goes through ProductRepositoryProxy (Proxy Pattern).

    This service is responsible for:
      - Listing all products
      - Fetching product details (via Proxy with cache)
    """

    def __init__(self, proxy: ProductRepositoryProxy):
        # CatalogService depends on the Proxy, not the real repository
        self._proxy = proxy

    def get_all_products(self) -> list[Product]:
        """Return all products (served from cache if available)."""
        return self._proxy.find_all()

    def get_product_detail(self, product_id: str) -> Product | None:
        """
        Return a single product by ID.
        The Proxy Pattern will log [CACHE HIT] or [CACHE MISS]
        so the caching behavior can be observed.
        """
        return self._proxy.find_by_id(product_id)
