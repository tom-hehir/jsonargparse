"""J61: with dataclass subclasses enabled, v5 fails to parse a class with a
field whose type accepts any value and whose default is a dataclass instance:
`vars() argument must have __dict__ attribute`.

The type can be `Any`, `object`, or one that can't be resolved (`Unvalidated`,
see J04 and J27). `ActionTypeHint._check_type` (`_typehints.py`) passes the
default, a plain `class_path` dict for these types, to `copy_provenance`, which
expects a Namespace.

Each case parses an empty object, so the field isn't even given a value.

Expected: 4.51, 4.53 OK (NOT REPRODUCED); 5.0.0 fails for the first three, and
the control, a field typed with the dataclass itself, parses (REPRODUCED).
Needs: jsonargparse only.
"""
import warnings
from dataclasses import dataclass, field
from typing import Any

warnings.simplefilter("ignore")
import jsonargparse
from jsonargparse import ArgumentParser, set_parsing_settings

set_parsing_settings(subclasses_enabled=["is_pure_dataclass"])


@dataclass
class Roles:
    fit: str = "train"


@dataclass
class AnyField:
    roles: Any = field(default_factory=Roles)


@dataclass
class ObjectField:
    roles: object = field(default_factory=Roles)


@dataclass
class UnresolvedField:
    roles: "NotImported" = field(default_factory=Roles)  # noqa: F821


@dataclass
class TypedField:
    roles: Roles = field(default_factory=Roles)


print("jsonargparse", jsonargparse.__version__)
results = {}
for cls in (AnyField, ObjectField, UnresolvedField, TypedField):
    p = ArgumentParser(exit_on_error=False)
    p.add_class_arguments(cls)
    try:
        p.parse_object({})
        results[cls] = "OK"
    except Exception as e:
        results[cls] = str(e).strip().splitlines()[-1].strip()
    print(f"  {cls.__name__:16}", results[cls])
failed = [cls for cls, r in results.items() if r != "OK"]
print("RESULT:", "REPRODUCED" if failed and TypedField not in failed else "NOT REPRODUCED")
