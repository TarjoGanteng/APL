"""
services/invoice_service.py

Transaction Domain Service.
Generates and displays the transaction invoice.
"""

from entities.invoice import Invoice


class InvoiceService:
    """
    Generates Invoice entities and renders them to the console.
    Part of the Transaction Domain.
    """

    def generate(self, product_name: str, quantity: int, total_price: float) -> Invoice:
        """
        Create and return a new Invoice.

        Args:
            product_name: Name of the purchased product.
            quantity: Number of units purchased.
            total_price: Total transaction amount.

        Returns:
            A populated Invoice entity.
        """
        invoice = Invoice(product_name, quantity, total_price)
        print(f"  [INVOICE] Invoice {invoice.invoice_id} generated.")
        return invoice

    def display(self, invoice: Invoice) -> None:
        """
        Render the invoice as a formatted console output.
        """
        border = "=" * 52
        inner = "-" * 52
        print()
        print(border)
        print("      ===  INVOICE FLASH SALE HARBOLNAS  ===")
        print(border)
        print(f"  Invoice ID   : {invoice.invoice_id}")
        print(f"  Tanggal      : {invoice.timestamp}")
        print(inner)
        print(f"  Produk       : {invoice.product_name}")
        print(f"  Jumlah       : {invoice.quantity} unit")
        print(f"  Total Bayar  : Rp {invoice.total_price:,.0f}")
        print(inner)
        print("  Status       : ✅ PEMBAYARAN BERHASIL")
        print(border)
        print()
