"""
repository/product_repository_proxy.py

=======================================================================
DESIGN PATTERN: PROXY PATTERN  (ADR-003)
=======================================================================

ProductRepositoryProxy bertindak sebagai "gatekeeper" antara
CatalogService dan RealProductRepository (database).

Alur kerja Proxy saat find_by_id dipanggil:
  1. Cek cache terlebih dahulu (via CacheManager Singleton).
  2. Jika CACHE HIT  → kembalikan data dari cache (tidak ke DB).
  3. Jika CACHE MISS → ambil dari RealProductRepository (database).
  4. Simpan hasil dari database ke dalam cache.
  5. Kembalikan data ke pemanggil.

Manfaat di Flash Sale (Harbolnas):
  - Jutaan request pembacaan produk dilayani dari cache, bukan DB.
  - Database hanya dipukul sekali per produk (pertama kali saja).
  - Sangat mengurangi query load ke database (ADR-001).
=======================================================================
"""

from entities.product import Product
from cache.cache_manager import CacheManager
from repository.repository_interface import ProductRepositoryInterface
from repository.real_repository import RealProductRepository


class ProductRepositoryProxy(ProductRepositoryInterface):
    """
    === PROXY PATTERN ===
    Intercepts all repository calls and applies a cache-aside strategy.
    CatalogService communicates ONLY with this class, never with
    RealProductRepository or ProductDatabase directly.
    """

    # Cache key prefixes
    _KEY_ALL = "products:all"
    _KEY_ITEM = "product:{id}"

    def __init__(self, real_repo: RealProductRepository):
        # ---------------------------------------------------------------
        # PROXY: wraps the real subject (RealProductRepository)
        # ---------------------------------------------------------------
        self._real_repo = real_repo

        # ---------------------------------------------------------------
        # SINGLETON: get the one-and-only CacheManager instance
        # ---------------------------------------------------------------
        self._cache: CacheManager = CacheManager.getInstance()

    # ------------------------------------------------------------------
    # find_all — cache the whole product list
    # ------------------------------------------------------------------

    def find_all(self) -> list[Product]:
        """
        PROXY LOGIC for listing all products:
        Check cache → if miss, hit database → store in cache → return.
        """
        key = self._KEY_ALL
        cached = self._cache.get(key)

        if cached is not None:
            # ---- CACHE HIT ----
            print("  [PROXY] find_all: CACHE HIT — returning from cache.")
            return cached

        # ---- CACHE MISS ----
        print("  [PROXY] find_all: CACHE MISS — forwarding to RealRepository.")
        products = self._real_repo.find_all()

        self._cache.put(key, products)
        return products

    # ------------------------------------------------------------------
    # find_by_id — per-item cache (most important for Harbolnas traffic)
    # ------------------------------------------------------------------

    def find_by_id(self, product_id: str) -> Product | None:
        """
        PROXY LOGIC for single-product lookup:
        Check cache → if miss, hit database → store in cache → return.
        Displays [CACHE HIT] or [CACHE MISS] for observability.
        """
        key = self._KEY_ITEM.format(id=product_id)
        cached = self._cache.get(key)

        if cached is not None:
            # ---- CACHE HIT ----
            print(f"\n  ✅ [CACHE HIT]  Product '{product_id}' served from cache.")
            return cached

        # ---- CACHE MISS ----
        print(f"\n  ⚠️  [CACHE MISS] Product '{product_id}' not in cache — querying database.")
        product = self._real_repo.find_by_id(product_id)

        if product:
            self._cache.put(key, product)

        return product

    # ------------------------------------------------------------------
    # update_stock — bypass cache and invalidate stale entry (ADR-001)
    # ------------------------------------------------------------------

    def update_stock(self, product_id: str, new_stock: int) -> bool:
        """
        PROXY LOGIC for stock updates:
        Write directly to database (write-through), then invalidate
        the cached entry so next read fetches fresh data.
        """
        # Write to real database
        result = self._real_repo.update_stock(product_id, new_stock)

        if result:
            # Invalidate stale cache entries to prevent serving outdated stock
            item_key = self._KEY_ITEM.format(id=product_id)
            list_key = self._KEY_ALL
            self._cache.remove(item_key)
            self._cache.remove(list_key)
            print(f"  [PROXY] Cache invalidated for product '{product_id}' after stock update.")

        return result
