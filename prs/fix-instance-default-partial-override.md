# Fix giving some parameters of a class instance default discarding its other values

Branch: `fix-instance-default-partial-override` (two commits, on main 3816e5e). Not pushed or opened. The changelog entries use #1053, the next free number on 2026-12-08; set the real number when opening.

---

## What does this PR do?

When a parameter's default is a class instance, giving only some of its
parameters silently discards the default's other values, and its class:

```python
class MyClass:
    def __init__(self, a: float = 0.0, b: int = 0):
        self.a = a
        self.b = b


@dataclass
class Data:
    my: MyClass = field(default_factory=lambda: MyClass(a=0.5))


parser.add_argument("--data", type=Data)
cfg = parser.parse_args(["--data.my.b=1"])
parser.instantiate(cfg).data.my  # a=0.0, b=1; expected a=0.5, b=1
```

The default also can't be dumped in a form that loads back:

```yaml
data:
  my: Unable to serialize instance <__main__.MyClass object at 0x...>
```

The same happens for a signature default when the AST resolver can't figure out
how it was instantiated, e.g. when the source isn't available or an argument
isn't a constant. If the default is an instance of a subclass, a different class
is built:

```python
class MySubclass(MyClass):
    pass


class Model:
    def __init__(self, my: MyClass = MySubclass(a=A)): ...


parser.add_class_arguments(Model, "model")
parser.parse_args(["--model.my.b=1"])  # gives MyClass(a=0.0, b=1)
```

### Cause

The AST resolver converts a class instance default in a signature, e.g.
`MyClass(a=0.5)`, to `class_path` and `init_args`. This isn't done for the
fields of dataclasses, whose `__init__` is generated and has no source, so their
defaults stay instances. When some parameters are then given, the subclass
branch of `adapt_typehints` doesn't use the instance as the previous value, and
builds the type's class from the given parameters alone.

### Fix

Two commits:

1. **Fail instead of discarding.** When the previous value is an instance of the
   type and the given value has no `class_path` (a dotted option, or a dict
   without `class_path`), parsing fails with an error that suggests a
   `class_path` with all its `init_args`, or `lazy_instance`. The instance's
   parameters are unknown, so this is the only result that isn't wrong.
2. **Recover the defaults of dataclass fields.** A field's class instance
   default is converted to `class_path` and `init_args`:
   - with `field(default_factory=MyClass)`, from the class itself, without the
     source;
   - otherwise by the AST resolver, from the dataclass source, given directly
     (`my: MyClass = MyClass(a=0.5)`), with `field(default=...)` or with
     `field(default_factory=lambda: ...)`, with the same limits as for
     signatures: keyword arguments with constant values. The source is that of
     the class that defines the field, so inherited and redefined fields get the
     right default.

   Dataclass-like defaults are left as they are, since they are already
   converted with their values. The keyword and class lookup of the existing
   signature code is moved to module functions, which both use.

With both, the first example gives `a=0.5, b=1`, keeps the class, and dumps:

```yaml
data:
  my:
    class_path: __main__.MyClass
    init_args:
      a: 0.5
      b: 0
```

and the second example fails with:

```
Parser key "model.my":
  Can't override parameters of the default <__main__.MySubclass object at 0x...>, since its init_args are unknown. Give a class_path with all its init_args, or a default with known init_args, e.g. using lazy_instance.
  Source: command line argument --model.my.b
```

### Testing

- `test_subclass_signature_instance_default_partial_override`: with the source
  unavailable, a dotted option and a dict without `class_path` both fail with
  the new error.
- `test_dataclass_field_instance_defaults_partial_override`: the four ways of
  giving the default keep their values and class when one parameter is given,
  and the default dumps as `class_path` and `init_args`.
- `test_dataclass_field_instance_defaults_inherited`: an inherited field uses
  the parent's default, and a redefined one its own.
- `test_dataclass_field_instance_defaults_unsupported`: a positional or
  non-constant argument gives the new error.
- `test_dataclass_field_instance_defaults_source_unavailable`: without the
  source, a directly given default stays an instance, and a class as
  `default_factory` is still converted.
- The new tests fail on main, except the last. The existing tests pass,
  including `test_subclass_signature_instance_default`, which covers an instance
  default that isn't overridden.

### Notes for review

- The two commits can be split into separate PRs if you prefer, but the first
  needs the second: alone, it makes the dataclass example fail rather than work,
  and also `field(default_factory=MyClass)`, which gives the right values on
  main.
- Not handled: `field(default_factory=partial(MyClass, a=0.5))`. The partial
  could be read without the source, but this PR keeps to what the AST resolver
  already supports for signatures.
- A dataclass given as a whole value, e.g. `--data='{"my": {"b": 1}}'`, still
  builds `my` from the given parameters alone, since the previous values of the
  fields aren't passed down on that path. That is unrelated to instance defaults.

## Before submitting

- [x] Did you read the [contributing guideline](https://github.com/mauvilsa/jsonargparse/blob/main/CONTRIBUTING.rst)?
- [x] If you used a **coding agent**, did you fully understand and validate all generated code and ensure it follows the contributing guidelines?
- [x] Did you update **the documentation**? (readme and public docstrings)
- [x] Did you write **unit tests** such that there is 100% coverage on related code? (required for bug fixes and new features)
- [x] Did you verify that new and existing **tests pass locally**?
- [x] If this is a **bug fix**, did you verify that the **tests fail without the code fix**?
- [ ] Did you make sure that all changes preserve **backward compatibility**?
  - **Mostly where results were silently wrong:** giving some parameters of an
    instance default whose `init_args` are still unknown now fails, where it
    used to build the type's class from the given parameters alone. That was
    right only if the default was of that class with its own defaults, e.g.
    `MyClass()` without the source available. Defaults that aren't overridden
    behave as before.
- [x] Did you update **the CHANGELOG** including a pull request link? (not for typos, docs, test updates, or minor internal changes/refactors)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
