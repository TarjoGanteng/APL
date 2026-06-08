"""
cache/cache_manager.py

=======================================================================
DESIGN PATTERN: SINGLETON PATTERN  (ADR-004)
=======================================================================

CacheManager menggunakan Singleton Pattern untuk memastikan hanya ada
SATU instance yang aktif selama aplikasi berjalan.

Implementasi:
  - Class variable `_instance` menyimpan satu-satunya instance.
  - Method `getInstance()` (class method) mengembalikan instance yang
    sudah ada atau membuat satu jika belum ada.
  - Constructor (`__init__`) dilindungi agar tidak dipanggil langsung.

Manfaat di Flash Sale:
  - Semua service berbagi satu cache yang sama (konsisten).
  - Tidak ada duplikasi data cache di memori.
=======================================================================
"""

from typing import Any


class CacheManager:
    """
    === SINGLETON PATTERN ===
    Manages an in-memory key-value cache store.
    Only one instance exists throughout the application lifecycle.
    """

    # ---------------------------------------------------------------
    # SINGLETON: class-level variable to hold the single instance
    # ---------------------------------------------------------------
    _instance: "CacheManager | None" = None

    def __init__(self):
        # Guard: prevent re-initialization if instance already created
        if CacheManager._instance is not None:
            raise RuntimeError(
                "CacheManager is a Singleton. Use CacheManager.getInstance() instead."
            )
        # Internal cache store
        self._cache: dict[str, Any] = {}
        print("  [CACHE] CacheManager instance created (Singleton initialized).")

    # ---------------------------------------------------------------
    # SINGLETON: factory method — the ONLY correct way to get instance
    # ---------------------------------------------------------------
    @classmethod
    def getInstance(cls) -> "CacheManager":
        """
        Returns the single CacheManager instance.
        Creates it on first call; returns existing on subsequent calls.
        """
        if cls._instance is None:
            cls._instance = CacheManager()
        return cls._instance

    # ---------------------------------------------------------------
    # Cache operations
    # ---------------------------------------------------------------

    def get(self, key: str) -> Any | None:
        """Retrieve a value from cache. Returns None if key not found."""
        return self._cache.get(key)

    def put(self, key: str, value: Any) -> None:
        """Store a value in cache under the given key."""
        self._cache[key] = value
        print(f"  [CACHE] Stored key='{key}'")

    def remove(self, key: str) -> None:
        """Remove a specific key from cache (e.g., after stock update)."""
        if key in self._cache:
            del self._cache[key]
            print(f"  [CACHE] Invalidated key='{key}'")

    def clear(self) -> None:
        """Clear the entire cache."""
        self._cache.clear()
        print("  [CACHE] All cache entries cleared.")

    def keys(self) -> list[str]:
        """Return all keys currently in cache."""
        return list(self._cache.keys())
