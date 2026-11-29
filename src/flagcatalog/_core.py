"""Feature flag definitions and isolated declaration contexts."""

from __future__ import annotations

import enum
import json
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, TypeAlias

FlagName: TypeAlias = str


@dataclass(frozen=True, slots=True)
class FlagInfo:
    """Metadata snapshot. Nested values are detached from the enum registry.

    A missing schema means a boolean JSON Schema. ``default_value`` is a
    fallback declaration, not the current runtime value of the flag.
    """

    description: str = ""
    task: str = ""
    headers: tuple[str, ...] = ()
    schema: dict[str, Any] | None = None
    default_value: Any = False

    @property
    def effective_schema(self) -> dict[str, Any]:
        """Return a detached schema, resolving the implicit boolean schema."""
        return deepcopy(self.schema) if self.schema is not None else {"type": "boolean"}

    def to_dict(self) -> dict[str, Any]:
        """Return detached metadata with a resolved schema and list of headers."""
        return {
            "description": self.description,
            "task": self.task,
            "headers": list(self.headers),
            "schema": self.effective_schema,
            "default_value": deepcopy(self.default_value),
        }


@dataclass(frozen=True, slots=True)
class FlagDef(FlagInfo):
    """Reusable declaration produced by :func:`flag`."""

    name: str | enum.auto = enum.auto()

    def __post_init__(self) -> None:
        if not isinstance(self.name, (str, enum.auto)):
            raise TypeError("Flag name must be a string or enum.auto()")
        if self.name == "":
            raise ValueError("Flag name must not be empty")
        if self.schema is not None and not isinstance(self.schema, dict):
            raise TypeError("schema must be a JSON Schema dictionary or None")
        if self.schema is None and not isinstance(self.default_value, bool):
            raise TypeError("Flags without an explicit schema require a boolean default")

    @property
    def info(self) -> FlagInfo:
        """Return an independent metadata snapshot without the name."""
        return FlagInfo(
            description=self.description,
            task=self.task,
            headers=self.headers,
            schema=deepcopy(self.schema),
            default_value=deepcopy(self.default_value),
        )


@dataclass(frozen=True, slots=True)
class _Context:
    headers: tuple[str, ...] = ()
    task: str = ""


_EMPTY_CONTEXT = _Context()
_context: ContextVar[_Context] = ContextVar("flagcatalog_context", default=_EMPTY_CONTEXT)


def flag(
    name: str | enum.auto | None = None,
    *,
    descr: str = "",
    task: str | None = None,
    schema: dict[str, Any] | None = None,
    default_value: Any = False,
) -> FlagDef:
    """Declare a flag, capturing the current block.

    Args:
        name: Explicit nonempty key, or an automatically generated enum name.
        descr: Human-readable description.
        task: Task reference. None inherits the block; an empty string clears it.
        schema: JSON Schema object. None means ``{"type": "boolean"}``.
        default_value: Fallback value; must be boolean when schema is omitted.

    Raises:
        TypeError: An implicit boolean flag has a non-boolean default.
        ValueError: An explicit name is empty.
    """
    context = _context.get()
    return FlagDef(
        name=enum.auto() if name is None else name,
        description=descr,
        task=context.task if task is None else task,
        headers=context.headers,
        schema=deepcopy(schema),
        default_value=deepcopy(default_value),
    )


@contextmanager
def block(header: str = "", task: str | None = None) -> Iterator[None]:
    """Group declarations using a context isolated across threads and async tasks.

    Nested blocks inherit headers and the task. An empty header adds no group;
    ``task=""`` explicitly clears the inherited task. State is restored on errors.
    """
    parent = _context.get()
    token = _context.set(
        _Context(
            headers=parent.headers + ((header,) if header else ()),
            task=parent.task if task is None else task,
        )
    )
    try:
        yield
    finally:
        _context.reset(token)


def _json_dump(value: Any, *, indent: int | None = 2) -> str:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, indent=indent)
