"""Static consumer contract, checked by mypy in CI."""

from flagcatalog import FlagEnum, FlagInfo, block, flag


class Features(FlagEnum):
    with block("Checkout"):
        EXPRESS = flag()
        RECEIPTS = "receipts"


def accepts_string(value: str) -> str:
    return value


key: str = accepts_string(Features.EXPRESS)
info: FlagInfo = Features.EXPRESS.info
registry: dict[str, FlagInfo] = Features.get_flag_description()
encoded: str = Features.to_json()
