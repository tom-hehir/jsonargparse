# Fix class default of a callable type dumped without its init_args in a union or dataclass default

Branch: `fix-protocol-class-default-dump` (one commit, on main 2656bf3). Opened as [#1045](https://github.com/mauvilsa/jsonargparse/pull/1045) on 2026-11-29, and merged on 2026-12-04 after the maintainer fixed the test.

---

## What does this PR do?

For a callable type that returns a class, such as `Callable[[], MyClass]` or a
protocol whose `__call__` returns `MyClass`, a class can be given as default:
calling the class gives the instance. When such a type is in a union, the
default is dumped as only the import path, without its `init_args`:

```python
class MyClass:
    def __init__(self, size: int = 1): ...


parser.add_argument("--value", type=Union[Callable[[], MyClass], int], default=MyClass)
print(parser.dump(parser.parse_args([])))
```

Dumped:

```yaml
value: __main__.MyClass
```

Expected, as for `type=Callable[[], MyClass]`:

```yaml
value:
  class_path: __main__.MyClass
  init_args:
    size: 1
```

The same happens for a field of a dataclass instance used as default, when
subclasses are enabled for dataclasses.

So the saved config doesn't record `size`. Loading it gives the class's
current defaults: if the default of `size` changes in the code, the saved
config silently gives a different value from the one used when it was saved.
Also, dumping the loaded config again gives the full form, so the two dumps
differ.

### Cause

`normalize_default_value` converts a class default to a `class_path` spec only
when the argument's own type is the callable type. In a union, or for a field
of a dataclass default, the class is kept as is, and is dumped as an import
path.

### Fix

`adapt_typehints` converts a class to a `class_path` spec when the type is a
callable that returns a class, next to where it already does this for an import
path given as a string. This applies wherever the type appears, so a union or a
dataclass default is dumped like a plain argument. It uses
`get_code_given_class_path`, as for a class given as a type, so a class defined
in a function still works.

### Testing

- `test_callable_protocol_class_default_nested_dump`, for a dataclass instance
  default and for a union: the dump has `class_path` and `init_args`, and
  loading it and dumping again gives the same dump. Both cases fail on main.
- The existing tests pass, and the changed lines are covered.

### Notes for review

In these positions, instantiating the default now gives a `functools.partial` of
the class with its `init_args`, instead of the class itself. A plain argument
already gives this, and so does the union when the same class is given in a
config or on the command line, so only an untouched default gave the class.
Calling it gives the same instance.

Not changed here: for a plain argument, `normalize_default_value` still uses
`get_import_path`, so a class defined in a function is rejected as default
there. Using `get_code_given_class_path` would fix that too. I can add it to
this PR or open a separate one.

## Before submitting

- [x] Did you read the [contributing guideline](https://github.com/mauvilsa/jsonargparse/blob/main/CONTRIBUTING.rst)?
- [x] If you used a **coding agent**, did you fully understand and validate all generated code and ensure it follows the contributing guidelines?
- [n/a] Did you update **the documentation**? (readme and public docstrings)
- [x] Did you write **unit tests** such that there is 100% coverage on related code? (required for bug fixes and new features)
- [x] Did you verify that new and existing **tests pass locally**?
- [x] If this is a **bug fix**, did you verify that the **tests fail without the code fix**?
- [ ] Did you make sure that all changes preserve **backward compatibility**?
  - **A very minor change, arguably not a break:** an untouched default in a
    union or dataclass default now instantiates to a `functools.partial` instead
    of the class itself. Saved configs load as before, in both directions. See
    the notes for review.
- [x] Did you update **the CHANGELOG** including a pull request link? (not for typos, docs, test updates, or minor internal changes/refactors)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
