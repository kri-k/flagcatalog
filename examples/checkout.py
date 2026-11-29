"""Boolean feature flags with nested groups and explicit names."""

from flagcatalog import FlagEnum, block, flag


class CheckoutFlags(FlagEnum):
    with block("Checkout", task="PAY-123"):
        EXPRESS = flag(descr="Offer one-click checkout to eligible customers.")
        SAVED_CARDS = flag(
            "saved_payment_methods",
            descr="Allow customers to reuse saved payment methods.",
            default_value=True,
        )
        with block("Receipts", task="PAY-145"):
            EMAIL_RECEIPTS = flag(descr="Send an email receipt after payment.")
            PDF_RECEIPTS = flag(descr="Attach a downloadable PDF receipt.")

    with block("Operations", task="OPS-12"):
        MAINTENANCE = flag(descr="Temporarily disable new checkout sessions.")
