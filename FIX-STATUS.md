# Fix branches: working notes

Open decisions and questions for each fix branch. The [README](README.md) has the order,
a one-line description, line counts and diff links for each; this file has the
rest. Draft texts are in [`prs/`](prs/) and [`issues/`](issues/); IDs link to
[`inventory.md`](inventory.md).

- **Branches**: on the fork, each cut from upstream `main` at 3b30c14, except
  J05, J14, J15 and J16 + J39, which are on `main` at 3816e5e. J14, J15 and
  J16 + J39 were rebased there on 2026-12-08 and are not pushed yet; the fork
  still has their older versions. Their changelog entries use placeholder
  numbers (J05 #1053, J16 + J39 #1054, J15 #1055, J14 #1056), to be set when
  each is opened.
- **Checks on every branch**: the new tests fail without the fix and pass with
  it; the full upstream suite passes on Python 3.12 and 3.14, apart from 2
  argcomplete tests that also fail on untouched `main` here; changed lines are
  covered; ruff is clean; mypy reports nothing new. Upstream's CI also runs the
  tests without PyYAML, where `dump` gives JSON, so a test must not assume YAML
  output (use `json_or_yaml_load`); #1045's first test did, and failed there.
- **Coding agent checkbox**: the PR template asks "If you used a coding agent,
  did you fully understand and validate all generated code". That box is left
  unticked in every draft until the code has been reviewed.
- **PR or issue**: the bug template asks for a PR directly when the bug and its
  fix are understood, so PR is the default. Issue first is for behaviour the
  maintainer may consider intended, or that needs his design choice.

**Priority** (README order): 🟢 merged upstream · 🔵 opened upstream · 🟠 higher priority ·
🟡 lower priority · ⚪ superseded.

## Decisions and flags for each branch

| | ID | Branch (diff on GitHub) | Decisions or flags | Port to v4 |
|---|---|---|---|---|
| 🟢 | [J01](inventory.md#j01) | [`fix-factory-protocol-instances`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-factory-protocol-instances) | Merged as #1043 (2026-11-27). The `Callable[..., Class]` part (old commit 2) is held back on the local branch `fix-callable-class-instances`, since #959 restricted it on purpose; it is not offered in the PR. Doesn't apply to v4 as is | manual |
| 🟢 | [J59](inventory.md#j59) | [`fix-unset-sentinel-none-dump`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-unset-sentinel-none-dump) | Merged as #1044 (2026-12-03), with the maintainer's approach instead of ours: rather than moving `NoneType` first, the subtypes that wrongly accepted `None` now reject it, and a registered serializer is applied only to values of its type. That also fixed J37's serializer part and J13's `null` part | not backported |
| 🟢 | [J24](inventory.md#j24) | [`fix-protocol-class-default-dump`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-protocol-class-default-dump) | Merged as #1045 (2026-12-04). The maintainer fixed the test, which assumed YAML output, and kept the `get_code_given_class_path` fix. Workaround until a release has it: reload configs only with the code version that saved them | not backported |
| 🟠 | [J16](inventory.md#j16) + [J39](inventory.md#j39) | [`fix-default-instance-non-field-attributes`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-default-instance-non-field-attributes) | Reads `__init__` parameters with `getattr`, which also fixes slotted dataclasses (J39) on the same lines. One commit, rebased on 3816e5e (2026-12-08), not pushed. Changelog placeholder #1054. PR text saved in `prs/` | manual |
| 🟠 | [J05](inventory.md#j05) | [`fix-instance-default-partial-override`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-instance-default-partial-override) | Two commits on main 3816e5e, pushed: (1) fail on a partial override of an instance default with unknown `init_args`; (2) convert dataclass field instance defaults (class `default_factory` at runtime; `C(k=1)`, `field(default=...)`, `field(default_factory=lambda: ...)` via the AST resolver). Commit 1 alone would make `field(default_factory=MyClass)` fail, so they go together. Changelog uses #1053 as a placeholder; set the real number when opening. Not handled: `partial(...)` factories, and a whole dataclass value given as JSON | manual |
| 🟠 | [J14](inventory.md#j14) | [`fix-str-value-read-as-config`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-str-value-read-as-config) | Precedent: the maintainer fixed the same symptom for `os.PathLike` unions (#516/#518). The prototype keeps a path when the file is plain text; it doesn't remove the repeated reads of large files. Rebased on 3816e5e (2026-12-08), not pushed. Changelog placeholder #1056 | manual |
| 🟡 | [J04](inventory.md#j04) + [J44](inventory.md#j44) | [`fix-inherited-annotation-namespace`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-inherited-annotation-namespace) | Mirrors upstream's own per-module resolution (#936). Changes the same function as J27 | manual (trivial) |
| 🟠 | [J15](inventory.md#j15) | [`fix-subscripted-generic-init-args`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-subscripted-generic-init-args) | Rebased on 3816e5e (2026-12-08), not pushed. Changelog placeholder #1055 | manual (3 lines) |
| 🟡 | [J26](inventory.md#j26) | [`fix-tagged-union-instance-default`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-tagged-union-instance-default) | Reworked for #1038: switching member discards the old member's values (`C(n=5)` + `{"tag": "b"}` gives `B()`, where 4.49 gave `B(n=5)`). Consistent with #1038 | manual |
| 🟡 | [J13](inventory.md#j13) | [`fix-pathlike-coercion`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-pathlike-coercion) | Whether `os.PathLike` should reject `7` or lists is left as a question: rejecting would break numeric paths like `path: 2024`. The `null` part is now upstream (#1044, done the same way, with a deserializer that rejects `None`), so a rebase would leave only the coercion part | applies |
| 🟡 | [J43](inventory.md#j43) | [`fix-parse-object-mutates-input`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-parse-object-mutates-input) | Also changes one line in `_link_arguments.py`, which relied on the mutation being fixed | manual |
| 🟡 | [J09](inventory.md#j09) | [`fix-dump-container-defaults`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-dump-container-defaults) | Stricter: a `list[Base]` default holding a subclass instance with extra fields now fails at parse time, like a single `Base = Sub()` default already does | doesn't apply (function not on v4) |
| 🟡 | [J27](inventory.md#j27) | [`fix-unevaluable-annotation-fallback`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-unevaluable-annotation-fallback) | Asks the maintainer whether the fallback to `Unvalidated` should warn instead of logging at DEBUG; no warning added | manual (trivial) |
| 🟡 | [J17](inventory.md#j17) | [`fix-protocol-private-members-message`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-protocol-private-members-message) | Message-only change; the maintainer may prefer counting private members, or a warning when the parser is built | manual |
| 🟡 | [J10](inventory.md#j10) | [`fix-parsing-settings-idempotent`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-parsing-settings-idempotent) | Keeps the "unknown name" error, at the cost of one small set; the one-line alternative is in the draft. Getter and scoped API left as follow-ups | applies |
| 🟡 | [J47](inventory.md#j47) | [`fix-default-factory-error-context`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-default-factory-error-context) | Re-raises as `ValueError` (same wording as the existing wrapper nearby), so the exception type changes; `add_note` isn't used in the codebase | applies |
| ⚪ | [J39](inventory.md#j39) | [`fix-slotted-dataclass-default`](https://github.com/mauvilsa/jsonargparse/compare/main...tom-hehir:jsonargparse:fix-slotted-dataclass-default) | Superseded by J16's commit 2; keep only if J16 isn't filed | manual |

J23 turned out to be intended (see its entry). J12 has an issue draft and no
branch.

## Open questions

- J01's held-back `Callable` part: check `Callable` by return type only, or a stricter signature check?
- J10: a public getter for parsing settings, and a scoped setting API (follow-ups).
- J13: should `os.PathLike` reject non-strings?
- J27: warn when a class or field falls back to `Unvalidated`?

## Dependencies between branches

- J27 and J04 change the same function, so whichever is merged second needs
  rebasing.

## No fix branch

J02 (jaxtyping), J18 + J31 (stubs setting), and J33, J34, J35, J36, J61, J62. J31
has a tested one-line fix, and J61 a tested two-line fix.
