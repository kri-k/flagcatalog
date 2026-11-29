"""Typed configuration defaults described with JSON Schema."""

from flagcatalog import FlagEnum, block, flag


class SearchFlags(FlagEnum):
    with block("Search", task="SEARCH-42"):
        NEW_RANKER = flag(descr="Use the experimental ranking model.")
        PAGE_SIZE = flag(
            descr="Maximum number of results returned on one page.",
            schema={"type": "integer", "minimum": 1, "maximum": 100},
            default_value=20,
        )
        RANKING_MODE = flag(
            descr="Select the ranking strategy.",
            schema={"type": "string", "enum": ["relevance", "recent", "popular"]},
            default_value="relevance",
        )
        with block("Filters"):
            CATEGORIES = flag(
                descr="Categories offered in the search filters.",
                schema={"type": "array", "items": {"type": "string"}, "uniqueItems": True},
                default_value=["books", "music", "games"],
            )
            CACHE = flag(
                descr="Cache settings for search responses.",
                schema={
                    "type": "object",
                    "properties": {
                        "enabled": {"type": "boolean"},
                        "ttl_seconds": {"type": "integer", "minimum": 0},
                    },
                    "required": ["enabled", "ttl_seconds"],
                    "additionalProperties": False,
                },
                default_value={"enabled": True, "ttl_seconds": 60},
            )
