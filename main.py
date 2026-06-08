# -*- coding: utf-8 -*-
"""
main.py
=======================================================================
Sistem Flash Sale Harbolnas - CLI Application (Proof of Concept)
=======================================================================

Mata Kuliah : Arsitektur Perangkat Lunak
Tujuan      : PoC implementasi design pattern untuk sistem Flash Sale

Design Patterns yang diimplementasikan:
  1. Proxy Pattern    → ProductRepositoryProxy   (ADR-003)
  2. Singleton Pattern → CacheManager            (ADR-004)
  3. Template Method   → CheckoutProcess         (ADR-005)

Architecture Decision Records:
  ADR-001 : Cache Layer mengurangi query langsung ke database
  ADR-002 : CatalogService & CheckoutService dipisah
  ADR-003 : Proxy Pattern pada Product Repository
  ADR-004 : Singleton Pattern pada CacheManager
  ADR-005 : Template Method Pattern pada Checkout Process
=======================================================================
"""

import os
import sys
import time

# -----------------------------------------------------------------------
# Dependency wiring (Composition Root)
# -----------------------------------------------------------------------
from database.product_database import ProductDatabase
from cache.cache_manager import CacheManager
from repository.real_repository import RealProductRepository
from repository.product_repository_proxy import ProductRepositoryProxy
from services.catalog_service import CatalogService
from services.inventory_service import InventoryService
from services.payment_service import PaymentService
from services.invoice_service import InvoiceService
from services.checkout_service import CheckoutService
from patterns.flash_sale_checkout import FlashSaleCheckout


# ─── ANSI color helpers ─────────────────────────────────────────────────
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    CYAN    = "\033[96m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    RED     = "\033[91m"
    MAGENTA = "\033[95m"
    WHITE   = "\033[97m"
    DIM     = "\033[2m"
    BLUE    = "\033[94m"


def colored(text: str, *codes: str) -> str:
    return "".join(codes) + text + C.RESET


def _setup_utf8():
    """Ensure stdout uses UTF-8 on Windows to support Unicode characters."""
    if sys.platform == "win32":
        import io
        sys.stdout = io.TextIOWrapper(
            sys.stdout.buffer, encoding="utf-8", errors="replace"
        )
        os.system("chcp 65001 >nul 2>&1")


# ─── UI Helpers ─────────────────────────────────────────────────────────

def print_banner():
    banner = f"""
{C.CYAN}{C.BOLD}
  +======================================================+
  |       [SISTEM FLASH SALE HARBOLNAS]                  |
  |       Proof of Concept - Arsitektur Perangkat Lunak  |
  +======================================================+
  |  Pattern : Proxy | Singleton | Template Method       |
  |  ADR     : 001 | 002 | 003 | 004 | 005              |
  +======================================================+
{C.RESET}"""
    print(banner)


def print_scenario_header(number: int, title: str, pattern: str):
    """Print a styled header for each scenario."""
    width = 60
    separator = "=" * width
    print(f"\n{colored(separator, C.BLUE + C.BOLD)}")
    print(colored(f"  SKENARIO {number}: {title}", C.YELLOW + C.BOLD))
    print(colored(f"  Design Pattern: {pattern}", C.CYAN))
    print(colored(separator, C.BLUE + C.BOLD))


def print_section(label: str):
    print(colored(f"\n  ── {label} ──", C.MAGENTA + C.BOLD))


def print_result_ok(msg: str):
    print(colored(f"  ✅ {msg}", C.GREEN))


def print_result_info(msg: str):
    print(colored(f"  ℹ️  {msg}", C.CYAN))


def print_result_warn(msg: str):
    print(colored(f"  ⚠️  {msg}", C.YELLOW))


def print_result_error(msg: str):
    print(colored(f"  ❌ {msg}", C.RED))


def print_products_table(products):
    """Render products in a formatted table."""
    print(colored(
        f"\n  {'ID':<8} {'Nama Produk':<30} {'Harga':>16} {'Stok':>6}",
        C.CYAN + C.BOLD
    ))
    print(colored("  " + "-" * 64, C.DIM))
    for p in products:
        stok_color = C.GREEN if p.stock > 5 else (C.YELLOW if p.stock > 0 else C.RED)
        print(
            f"  {colored(p.id, C.MAGENTA):<16}"
            f" {p.name:<30}"
            f" {colored(f'Rp {p.price:>13,.0f}', C.WHITE)}"
            f" {colored(str(p.stock), stok_color):>12}"
        )


# ─── Application Bootstrap ───────────────────────────────────────────────
def bootstrap():
    """
    Composition Root: wire all dependencies together.
    This is the only place where concrete classes are instantiated
    and wired to their dependencies.
    """
    print(colored("\n  ⚙️  Initializing application...", C.DIM))

    db             = ProductDatabase()
    CacheManager.getInstance()
    real_repo      = RealProductRepository(db)
    proxy          = ProductRepositoryProxy(real_repo)
    catalog_svc    = CatalogService(proxy)
    inventory_svc  = InventoryService(proxy)
    payment_svc    = PaymentService()
    invoice_svc    = InvoiceService()
    flash_checkout = FlashSaleCheckout(proxy, inventory_svc, payment_svc, invoice_svc)
    checkout_svc   = CheckoutService(flash_checkout)

    print(colored("  ✅ Application initialized successfully.\n", C.GREEN))
    return catalog_svc, checkout_svc, proxy


# ═══════════════════════════════════════════════════════════════════════
#  SKENARIO 1 — Proxy Pattern: Lihat Semua Produk
# ═══════════════════════════════════════════════════════════════════════
def scenario_1_list_products(catalog: CatalogService):
    print_scenario_header(1, "LIHAT SEMUA PRODUK", "Proxy Pattern (ADR-003)")

    print_section("Memanggil catalog.get_all_products() melalui ProductRepositoryProxy")
    products = catalog.get_all_products()

    if not products:
        print_result_error("Tidak ada produk tersedia.")
        return

    print_products_table(products)
    print_result_info("Data dilayani melalui ProductRepositoryProxy → RealProductRepository.")


# ═══════════════════════════════════════════════════════════════════════
#  SKENARIO 2 — Proxy + Singleton: Cache Miss vs Cache Hit
# ═══════════════════════════════════════════════════════════════════════
def scenario_2_cache_demo(catalog: CatalogService):
    print_scenario_header(
        2,
        "DEMO CACHE: CACHE MISS vs CACHE HIT",
        "Proxy Pattern (ADR-003) + Singleton CacheManager (ADR-004)"
    )

    # Use the first available product
    all_products = catalog.get_all_products()
    if not all_products:
        print_result_error("Tidak ada produk untuk di-demo.")
        return

    demo_id = all_products[0].id
    print_result_info(f"Produk yang digunakan untuk demo: {colored(demo_id, C.MAGENTA + C.BOLD)}")

    # ── Akses ke-1: harus CACHE MISS ─────────────────────────────────
    print_section(f"Akses ke-1  →  ID: {demo_id}  (diharapkan: CACHE MISS)")
    product = catalog.get_product_detail(demo_id)
    if product:
        print_result_ok(f"Produk ditemukan: {product.name}  |  Harga: Rp {product.price:,.0f}  |  Stok: {product.stock}")

    # ── Akses ke-2: harus CACHE HIT ──────────────────────────────────
    print_section(f"Akses ke-2  →  ID: {demo_id}  (diharapkan: CACHE HIT)")
    product2 = catalog.get_product_detail(demo_id)
    if product2:
        print_result_ok(f"Produk ditemukan: {product2.name}  |  Harga: Rp {product2.price:,.0f}  |  Stok: {product2.stock}")

    # ── Tampilkan isi cache ───────────────────────────────────────────
    print_section("Isi Cache Setelah 2x Akses")
    cache = CacheManager.getInstance()
    keys  = cache.keys()
    if keys:
        for key in keys:
            print(f"  [CACHED] {colored(key, C.MAGENTA)}")
    else:
        print_result_warn("Cache masih kosong (implementasi cache mungkin belum aktif di Proxy).")


# ═══════════════════════════════════════════════════════════════════════
#  SKENARIO 3 — Singleton Pattern: Verifikasi Instance
# ═══════════════════════════════════════════════════════════════════════
def scenario_3_singleton_verify():
    print_scenario_header(3, "VERIFIKASI SINGLETON CACHEMANAGER", "Singleton Pattern (ADR-004)")

    print_section("Memanggil CacheManager.getInstance() sebanyak 3x")
    cache1 = CacheManager.getInstance()
    cache2 = CacheManager.getInstance()
    cache3 = CacheManager.getInstance()

    print(f"  Instance #1  →  id: {colored(str(id(cache1)), C.MAGENTA)}")
    print(f"  Instance #2  →  id: {colored(str(id(cache2)), C.MAGENTA)}")
    print(f"  Instance #3  →  id: {colored(str(id(cache3)), C.MAGENTA)}")

    all_same = (cache1 is cache2 is cache3)
    if all_same:
        print_result_ok("Semua instance IDENTIK → Singleton Pattern berjalan dengan benar.")
    else:
        print_result_error("Instance berbeda-beda → Singleton Pattern TIDAK berjalan dengan benar!")

    print_section("Penjelasan ADR-004")
    print(colored(
        "  CacheManager menggunakan class-level attribute _instance\n"
        "  sehingga hanya satu objek yang pernah dibuat selama runtime.",
        C.DIM
    ))


# ═══════════════════════════════════════════════════════════════════════
#  SKENARIO 4 — Template Method: Checkout Sukses
# ═══════════════════════════════════════════════════════════════════════
def scenario_4_checkout_success(catalog: CatalogService, checkout_svc: CheckoutService):
    print_scenario_header(
        4,
        "CHECKOUT SUKSES",
        "Template Method Pattern (ADR-005)"
    )

    # Pilih produk yang stoknya cukup
    all_products = catalog.get_all_products()
    target = next((p for p in all_products if p.stock >= 2), None)

    if not target:
        print_result_warn("Tidak ada produk dengan stok >= 2. Skenario dilewati.")
        return

    qty = 1
    print_result_info(
        f"Produk dipilih otomatis: {colored(target.name, C.BOLD + C.WHITE)}"
        f"  |  ID: {colored(target.id, C.MAGENTA)}"
        f"  |  Stok: {target.stock}"
        f"  |  Qty order: {qty}"
    )

    print_section("Urutan Template Method: checkStock → lockStock → processPayment → reduceStock → generateInvoice")
    success = checkout_svc.checkout(target.id, qty)

    if success:
        print_result_ok("Checkout BERHASIL → Template Method selesai dieksekusi.")
    else:
        print_result_error("Checkout GAGAL.")


# ═══════════════════════════════════════════════════════════════════════
#  SKENARIO 5 — Template Method: Checkout Gagal (Stok Tidak Cukup)
# ═══════════════════════════════════════════════════════════════════════
def scenario_5_checkout_fail(catalog: CatalogService, checkout_svc: CheckoutService):
    print_scenario_header(
        5,
        "CHECKOUT GAGAL — STOK TIDAK CUKUP",
        "Template Method Pattern (ADR-005) — Guard Clause: checkStock"
    )

    all_products = catalog.get_all_products()
    target = next((p for p in all_products if p.stock >= 0), None)

    if not target:
        print_result_warn("Tidak ada produk tersedia.")
        return

    qty_impossible = 9999
    print_result_info(
        f"Produk: {colored(target.name, C.BOLD + C.WHITE)}"
        f"  |  ID: {colored(target.id, C.MAGENTA)}"
        f"  |  Stok: {target.stock}"
        f"  |  Qty order: {colored(str(qty_impossible), C.RED + C.BOLD)}  ← sengaja melebihi stok"
    )

    print_section("Eksekusi checkout() dengan qty melebihi stok")
    success = checkout_svc.checkout(target.id, qty_impossible)

    if not success:
        print_result_ok("Checkout DITOLAK dengan benar → checkStock berhasil memblokir transaksi.")
    else:
        print_result_warn("Checkout lolos padahal stok tidak cukup → ada masalah pada checkStock.")


# ═══════════════════════════════════════════════════════════════════════
#  SKENARIO 6 — Reset & Verifikasi Cache Setelah Checkout
# ═══════════════════════════════════════════════════════════════════════
def scenario_6_cache_reset(catalog: CatalogService):
    print_scenario_header(
        6,
        "RESET CACHE & VERIFIKASI",
        "Singleton Pattern (ADR-004) — Cache Lifecycle"
    )

    # Populate cache dulu
    all_products = catalog.get_all_products()
    if all_products:
        catalog.get_product_detail(all_products[0].id)

    cache = CacheManager.getInstance()

    print_section("Isi Cache SEBELUM Reset")
    keys_before = cache.keys()
    if keys_before:
        for k in keys_before:
            print(f"  [KEY] {colored(k, C.MAGENTA)}")
        print_result_info(f"Total: {len(keys_before)} entri cache.")
    else:
        print_result_warn("Cache kosong (implementasi cache mungkin belum aktif).")

    print_section("Melakukan cache.clear()")
    cache.clear()
    print_result_ok("cache.clear() dipanggil.")

    print_section("Isi Cache SETELAH Reset")
    keys_after = cache.keys()
    if not keys_after:
        print_result_ok("Cache berhasil dikosongkan → 0 entri.")
    else:
        print_result_error(f"Masih ada {len(keys_after)} entri cache setelah reset!")


# ═══════════════════════════════════════════════════════════════════════
#  SUMMARY
# ═══════════════════════════════════════════════════════════════════════
def print_summary():
    width = 60
    print(f"\n{colored('=' * width, C.CYAN + C.BOLD)}")
    print(colored("  RINGKASAN HASIL SKENARIO", C.CYAN + C.BOLD))
    print(colored('=' * width, C.CYAN + C.BOLD))

    rows = [
        ("Skenario 1", "Lihat Semua Produk",              "Proxy Pattern"),
        ("Skenario 2", "Demo Cache Miss vs Cache Hit",    "Proxy + Singleton"),
        ("Skenario 3", "Verifikasi Singleton",            "Singleton Pattern"),
        ("Skenario 4", "Checkout Sukses",                 "Template Method"),
        ("Skenario 5", "Checkout Gagal (stok habis)",     "Template Method"),
        ("Skenario 6", "Reset & Verifikasi Cache",        "Singleton Pattern"),
    ]

    print(colored(f"\n  {'#':<14} {'Deskripsi':<35} {'Pattern'}", C.WHITE + C.BOLD))
    print(colored("  " + "-" * 70, C.DIM))
    for skenario, deskripsi, pattern in rows:
        print(f"  {colored(skenario, C.YELLOW):<22} {deskripsi:<35} {colored(pattern, C.CYAN)}")

    print(f"\n{colored('=' * width, C.CYAN + C.BOLD)}")
    print(colored("  PoC selesai dieksekusi. Semua skenario telah dijalankan.", C.GREEN + C.BOLD))
    print(colored('=' * width, C.CYAN + C.BOLD))
    print()


# ─── Entry Point ─────────────────────────────────────────────────────────
def main():
    _setup_utf8()
    print_banner()

    catalog_svc, checkout_svc, proxy = bootstrap()

    # ── Jalankan semua skenario secara otomatis ──────────────────────
    scenario_1_list_products(catalog_svc)
    scenario_2_cache_demo(catalog_svc)
    scenario_3_singleton_verify()
    scenario_4_checkout_success(catalog_svc, checkout_svc)
    scenario_5_checkout_fail(catalog_svc, checkout_svc)
    scenario_6_cache_reset(catalog_svc)

    print_summary()


if __name__ == "__main__":
    main()
