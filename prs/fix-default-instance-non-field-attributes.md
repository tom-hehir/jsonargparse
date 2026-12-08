# Fix dataclass instance defaults with non-init attributes or slots failing

Branch: `fix-default-instance-non-field-attributes` (one commit, on main 3816e5e). Not opened. The changelog entries use #1054 as a placeholder; set the real number when opening.

---

## What does this PR do?

A dataclass instance given as default of a union, `Optional` or subclass type is
rejected when it has attributes that are not `__init__` parameters, e.g. an
`init=False` field or an attribute set in `__post_init__`:

```python
@dataclasses.dataclass
class Data:
    a: int = 1

    def __post_init__(self):
        self._cache = self.a * 10


parser.add_argument("--data", type=Optional[Data], default=Data())
parser.parse_args([])
```

Gives:

```
Parser key "data":
  Expected type: Optional[Data]. Got value: {'a': 1, '_cache': 10}
  Subtype errors:
    - Data: Problem with given class_path '__main__.Data':
        Option '_cache' is not accepted
```

Expected: `data` is `Namespace(a=1)`, as it already is with `type=Data`.

Also, a dataclass with `slots=True` as default fails with
`TypeError: vars() argument must have __dict__ attribute`, even for a plain
`type=DataSlots`.

### Cause

`convert_to_dict` builds the `init_args` of a dataclass instance from
`vars(value)`, so every instance attribute is included. For a plain dataclass
type, `add_class_arguments` skips keys that are not arguments, but a union,
`Optional` or subclass type has no such filter. And `vars()` fails for a
dataclass with slots, which has no `__dict__`.

### Fix

For dataclasses, `convert_to_dict` reads only the parameters of the class's
signature, with `getattr`. These are the keys the class's parser accepts, so the
result matches a plain dataclass type. The signature is used rather than
`dataclasses.fields()`, so that a hand-written `__init__`
(`@dataclass(init=False)`) and an `InitVar` stored under its own name keep
working.

### Testing

- `test_dataclass_instance_default_non_init_attributes`: a dataclass with an
  `init=False` field and an attribute set in `__post_init__`, as default of an
  `Optional` type and of a base dataclass type with subclasses enabled. A
  command-line value parses and instantiates, the dump leaves out those
  attributes, and it parses back to the same config.
- `test_dataclass_slots_instance_default`: a `slots=True` dataclass instance as
  default of the type and of its `Optional`, checking parse, instantiate and
  dump.
- Both tests fail on main. The existing tests pass, and the changed lines are
  covered.

### Notes for review

- Two cases change from an error to dropping the attribute, as a plain dataclass
  type already does: an attribute set from an unresolved `**kwargs` of a
  hand-written `__init__`, and a pydantic dataclass field whose alias is its only
  accepted name. In both, the default's value is not kept, which is also the
  case for a plain type today.
- attrs classes have the same problem for `init=False` fields, since
  `attrs.asdict` includes them. This PR doesn't change attrs.

## Before submitting

- [x] Did you read the [contributing guideline](https://github.com/mauvilsa/jsonargparse/blob/main/CONTRIBUTING.rst)?
- [x] If you used a **coding agent**, did you fully understand and validate all generated code and ensure it follows the contributing guidelines?
- [n/a] Did you update **the documentation**? (readme and public docstrings)
- [x] Did you write **unit tests** such that there is 100% coverage on related code? (required for bug fixes and new features)
- [x] Did you verify that new and existing **tests pass locally**?
- [x] If this is a **bug fix**, did you verify that the **tests fail without the code fix**?
- [x] Did you make sure that all changes preserve **backward compatibility**?
- [x] Did you update **the CHANGELOG** including a pull request link? (not for typos, docs, test updates, or minor internal changes/refactors)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
