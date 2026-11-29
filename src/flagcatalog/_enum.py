"""Enum adapter; private CPython enum compatibility is confined to this module."""

from __future__ import annotations

import enum
from copy import deepcopy
from typing import Any

from ._core import FlagDef, FlagInfo, _json_dump, flag

_RESERVED_NAMES = frozenset(
    {
        "info",
        "get_flag_description",
        "to_dict",
        "to_json",
        "validate_defaults",
        "_flag_descriptions",
    }
)

# EnumDict is public on Python 3.13+. Earlier supported versions expose _EnumDict.
_EnumDict: Any = getattr(enum, "EnumDict", None) or enum._EnumDict


class _FlagNamespace(_EnumDict):  # type: ignore[misc]
    def __init__(self, namespace: Any) -> None:
        super().__init__()
        self.__dict__.update(namespace.__dict__)
        dict.update(self, namespace)
        self.descriptions: dict[str, FlagInfo] = {}

    def __setitem__(self, key: str, value: Any) -> None:
        if isinstance(value, enum.member) and isinstance(value.value, FlagDef):
            value = value.value
        definition = value if isinstance(value, FlagDef) else None
        if definition is not None:
            value = enum.auto() if isinstance(definition.name, enum.auto) else definition.name
        super().__setitem__(key, value)
        if key not in self._member_names:
            return
        if key in _RESERVED_NAMES:
            raise ValueError(f"Flag member name {key!r} conflicts with the catalog API")
        name = self[key]
        if not isinstance(name, str):
            raise TypeError(f"Expected a string flag name, got {type(name).__name__}")
        if not name:
            raise ValueError("Flag name must not be empty")
        if name in self.descriptions:
            raise ValueError(f"Duplicate flag name: {name!r}")
        self.descriptions[name] = (definition if definition is not None else flag(name)).info


class _FlagEnumMeta(enum.EnumType):
    _flag_descriptions: dict[str, FlagInfo]

    @classmethod
    def __prepare__(mcs, cls: str, bases: tuple[type, ...], **kwargs: Any) -> Any:  # type: ignore[override]
        # EnumType and type expose incompatible keyword signatures in typeshed.
        return _FlagNamespace(super().__prepare__(cls, bases, **kwargs))

    def __new__(mcs, name: str, bases: tuple[type, ...], namespace: Any, **kwargs: Any) -> Any:
        cls = super().__new__(mcs, name, bases, namespace, **kwargs)
        type.__setattr__(cls, "_flag_descriptions", deepcopy(namespace.descriptions))
        return cls


class FlagEnum(enum.StrEnum, metaclass=_FlagEnumMeta):
    """String enum with declaration metadata and deterministic catalog export.

    Members accept ``flag(...)``, a string, or ``enum.auto()``. Duplicate values
    are rejected. Properties, methods and ``_ignore_`` follow standard Enum rules.
    """

    @classmethod
    def get_flag_description(cls) -> dict[str, FlagInfo]:
        """Return a deep copy of the name-to-metadata registry."""
        registry: dict[str, FlagInfo] = cls._flag_descriptions
        return deepcopy(registry)

    @property
    def info(self) -> FlagInfo:
        """Return this member's detached metadata."""
        return deepcopy(type(self)._flag_descriptions[self.value])

    @classmethod
    def to_dict(cls) -> dict[str, Any]:
        """Export a versioned catalog in declaration order.

        Values must be JSON-serializable for :meth:`to_json`. No runtime flag
        evaluation or network calls take place.
        """
        return {
            "format_version": 1,
            "flags": [
                {"name": name, **info.to_dict()}
                for name, info in cls.get_flag_description().items()
            ],
        }

    @classmethod
    def to_json(cls, *, indent: int | None = 2) -> str:
        """Serialize the catalog as strict JSON, rejecting NaN and infinity."""
        return _json_dump(cls.to_dict(), indent=indent)

    @classmethod
    def validate_defaults(cls) -> None:
        """Validate schemas and defaults using the optional ``validation`` extra.

        Raises:
            ImportError: Install ``flagcatalog[validation]`` first.
            ValueError: A schema or default is invalid; the message names the flag.
        """
        try:
            from jsonschema import SchemaError, ValidationError
            from jsonschema.validators import validator_for
        except ImportError as exc:
            raise ImportError("Install flagcatalog[validation] to validate schemas") from exc

        for name, info in cls.get_flag_description().items():
            schema = info.effective_schema
            try:
                # JSON Schema validation alone accepts some non-JSON Python values.
                _json_dump(info.to_dict())
                validator = validator_for(schema)
                validator.check_schema(schema)
                validator(schema).validate(info.default_value)
            except (SchemaError, ValidationError, TypeError, ValueError) as exc:
                raise ValueError(f"Invalid definition for flag {name!r}: {exc}") from exc
