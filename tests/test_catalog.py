import asyncio
import builtins
import enum
import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError
from threading import Barrier

import pytest

from flagcatalog import FlagEnum, block, flag


def test_catalog_export_and_validation():
    class Features(FlagEnum):
        with block("Checkout", task="PAY-123"):
            ENABLED = flag(descr="Новая оплата")
            LIMIT = flag(schema={"type": "integer", "minimum": 1}, default_value=5)

    Features.validate_defaults()
    catalog = json.loads(Features.to_json())
    assert catalog == Features.to_dict()
    assert catalog["format_version"] == 1
    assert catalog["flags"][0] == {
        "name": "enabled",
        "description": "Новая оплата",
        "task": "PAY-123",
        "headers": ["Checkout"],
        "schema": {"type": "boolean"},
        "default_value": False,
    }
    assert Features.ENABLED == "enabled"
    assert Features("enabled") is Features.ENABLED
    assert Features.ENABLED.info.description == "Новая оплата"
    assert "Новая оплата" in Features.to_json()


def test_metadata_is_detached_at_every_boundary():
    schema = {"type": "array", "items": {"type": "string"}}
    default = ["a"]
    definition = flag(schema=schema, default_value=default)
    schema["items"]["type"] = "number"
    default.append("b")

    class Features(FlagEnum):
        A = definition

    definition.default_value.append("c")
    snapshot = Features.get_flag_description()
    snapshot["a"].default_value.append("d")
    snapshot["a"].schema["items"]["type"] = "null"
    snapshot.clear()
    export = Features.to_dict()
    export["flags"][0]["default_value"].append("e")
    assert Features.A.info.default_value == ["a"]
    assert Features.A.info.schema["items"]["type"] == "string"
    with pytest.raises(FrozenInstanceError):
        Features.A.info.task = "changed"


def test_context_inheritance_and_explicit_reset():
    with block("Outer", task="A"):
        with block("Inner"):
            assert flag().task == "A"
            assert flag(task="").task == ""
        with block(task=""):
            assert flag().task == ""
            assert flag().headers == ("Outer",)
    assert flag().headers == ()
    assert flag().task == ""


def test_context_restored_after_exception():
    with pytest.raises(RuntimeError), block("Group", task="A"):
        raise RuntimeError("stop")
    assert flag().headers == ()
    assert flag().task == ""


def test_thread_contexts_do_not_interfere():
    barrier = Barrier(2)

    def define(name):
        with block(name, task=name):
            barrier.wait(timeout=5)

            class Features(FlagEnum):
                A = "a"

            return Features.A.info

    with ThreadPoolExecutor(max_workers=2) as pool:
        values = list(pool.map(define, ["first", "second"]))
    assert [value.headers for value in values] == [("first",), ("second",)]
    assert [value.task for value in values] == ["first", "second"]


def test_async_contexts_do_not_interfere():
    async def define(name):
        with block(name):
            await asyncio.sleep(0)

            class Features(FlagEnum):
                A = flag()

            return Features.A.info.headers

    async def run():
        return await asyncio.gather(define("first"), define("second"))

    assert asyncio.run(run()) == [("first",), ("second",)]


@pytest.mark.parametrize(
    "kwargs, error",
    [
        ({"name": ""}, ValueError),
        ({"name": 1}, TypeError),
        ({"schema": []}, TypeError),
        ({"default_value": 1}, TypeError),
    ],
)
def test_invalid_declarations(kwargs, error):
    with pytest.raises(error):
        flag(**kwargs)


@pytest.mark.parametrize("value, error", [("", ValueError), (1, TypeError)])
def test_invalid_enum_members(value, error):
    with pytest.raises(error):

        class Features(FlagEnum):
            A = value


@pytest.mark.parametrize(
    "schema, default",
    [
        ({"type": "integer"}, "wrong"),
        ({"type": "unknown"}, False),
        ({"type": "number"}, float("nan")),
        ({}, object()),
    ],
)
def test_validation_errors_identify_flag(schema, default):
    class Features(FlagEnum):
        BROKEN = flag(schema=schema, default_value=default)

    with pytest.raises(ValueError, match="broken"):
        Features.validate_defaults()


def test_validation_extra_error(monkeypatch):
    original_import = builtins.__import__

    def import_without_jsonschema(name, *args, **kwargs):
        if name == "jsonschema":
            raise ImportError("not installed")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", import_without_jsonschema)
    with pytest.raises(ImportError, match=r"flagcatalog\[validation\]"):
        FlagEnum.validate_defaults()


def test_enum_nonmembers_and_functional_api():
    class Features(FlagEnum):
        helper = enum.nonmember("helper")
        A = enum.auto()

    assert Features.helper == "helper"
    assert list(Features.get_flag_description()) == ["a"]
    generated = FlagEnum("Generated", {"A": flag(), "B": "b"})
    assert [member.value for member in generated] == ["a", "b"]


def test_catalog_rejects_nonfinite_numbers():
    class Features(FlagEnum):
        A = flag(schema={"type": "number"}, default_value=float("inf"))

    with pytest.raises(ValueError):
        Features.to_json()


def test_empty_catalog():
    assert FlagEnum.to_dict() == {"format_version": 1, "flags": []}


@pytest.mark.parametrize(
    "name",
    [
        "info",
        "get_flag_description",
        "to_dict",
        "to_json",
        "validate_defaults",
        "_flag_descriptions",
    ],
)
def test_catalog_api_names_are_reserved(name):
    with pytest.raises(ValueError, match="conflicts with the catalog API"):
        FlagEnum("Features", {name: flag()})


def test_direct_definition_enforces_contract():
    from flagcatalog import FlagDef

    with pytest.raises(TypeError, match="boolean default"):
        FlagDef(default_value="invalid")
    with pytest.raises(ValueError, match="empty"):
        FlagDef(name="")


def test_forced_member_preserves_metadata():
    class Features(FlagEnum):
        A = enum.member(flag(descr="Forced member"))

    assert Features.A.value == "a"
    assert Features.A.info.description == "Forced member"
