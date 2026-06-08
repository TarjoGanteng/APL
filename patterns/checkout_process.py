"""
patterns/checkout_process.py

=======================================================================
DESIGN PATTERN: TEMPLATE METHOD PATTERN  (ADR-005)
=======================================================================

CheckoutProcess adalah abstract class yang mendefinisikan TEMPLATE METHOD
yaitu method `checkout()` — urutan langkah-langkah proses checkout
yang SELALU dijalankan dalam urutan yang sama:

  1. checkStock()       → cek ketersediaan stok
  2. lockStock()        → kunci stok sementara (cegah overselling)
  3. processPayment()   → proses pembayaran
  4. reduceStock()      → kurangi stok permanen
  5. generateInvoice()  → buat dan tampilkan invoice

Setiap langkah didefinisikan sebagai abstract method yang HARUS
diimplementasikan oleh concrete subclass (misal: FlashSaleCheckout).

Manfaat:
  - Urutan checkout tidak bisa diubah oleh subclass (invariant).
  - Logika spesifik per jenis checkout bisa disesuaikan di subclass.
  - Open/Closed Principle: tambah jenis checkout baru tanpa ubah template.
=======================================================================
"""

from abc import ABC, abstractmethod


class CheckoutProcess(ABC):
    """
    === TEMPLATE METHOD PATTERN — Abstract Class ===

    Defines the fixed skeleton (sequence) of the checkout algorithm.
    Subclasses must implement each individual step,
    but cannot alter the overall order of operations.
    """

    # ---------------------------------------------------------------
    # TEMPLATE METHOD — defines the invariant checkout sequence
    # ---------------------------------------------------------------
    def checkout(self, product_id: str, quantity: int) -> bool:
        """
        The Template Method.
        Orchestrates the full checkout process in strict order.
        Subclasses CANNOT override this method.

        Returns:
            True if checkout completed successfully, False otherwise.
        """
        print("\n  [TEMPLATE] Starting checkout sequence...")
        print("  " + "-" * 46)

        # Step 1: Check stock availability
        print("  [STEP 1/5] Checking stock availability...")
        if not self.checkStock(product_id, quantity):
            print("  ❌ Checkout ABORTED: Insufficient stock.")
            return False

        # Step 2: Lock stock to prevent race conditions
        print("  [STEP 2/5] Locking stock...")
        if not self.lockStock(product_id, quantity):
            print("  ❌ Checkout ABORTED: Failed to lock stock.")
            return False

        # Step 3: Process payment
        print("  [STEP 3/5] Processing payment...")
        payment_success = self.processPayment(product_id, quantity)

        if not payment_success:
            # Rollback: release the lock on payment failure
            print("  ↩️  Rolling back stock lock due to payment failure...")
            self.rollbackLock(product_id, quantity)
            print("  ❌ Checkout ABORTED: Payment declined.")
            return False

        # Step 4: Permanently reduce stock
        print("  [STEP 4/5] Reducing stock...")
        if not self.reduceStock(product_id, quantity):
            print("  ❌ Checkout ABORTED: Failed to reduce stock.")
            return False

        # Step 5: Generate and display invoice
        print("  [STEP 5/5] Generating invoice...")
        self.generateInvoice(product_id, quantity)

        print("  [TEMPLATE] Checkout sequence COMPLETED successfully.")
        return True

    # ---------------------------------------------------------------
    # Abstract steps — must be implemented by concrete subclasses
    # ---------------------------------------------------------------

    @abstractmethod
    def checkStock(self, product_id: str, quantity: int) -> bool:
        """Step 1: Verify sufficient stock is available."""
        pass

    @abstractmethod
    def lockStock(self, product_id: str, quantity: int) -> bool:
        """Step 2: Temporarily lock stock to prevent overselling."""
        pass

    @abstractmethod
    def processPayment(self, product_id: str, quantity: int) -> bool:
        """Step 3: Charge the customer."""
        pass

    @abstractmethod
    def rollbackLock(self, product_id: str, quantity: int) -> None:
        """Rollback: Release stock lock if payment fails."""
        pass

    @abstractmethod
    def reduceStock(self, product_id: str, quantity: int) -> bool:
        """Step 4: Permanently deduct purchased quantity from stock."""
        pass

    @abstractmethod
    def generateInvoice(self, product_id: str, quantity: int) -> None:
        """Step 5: Create and display the transaction invoice."""
        pass
