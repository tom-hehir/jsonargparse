"""J62: with `unset_sentinel=True`, a typed option without a default in a
mutually exclusive group fails to parse when it is not given.

`ActionsContainer.add_argument` (`_core.py`) gives an option without a default
the sentinel. An exclusive group is argparse's own class, so its options keep
`None`, which is then checked against the type.

Expected: every version fails for the exclusive group, and parses the same
option in a normal group or with the setting off (REPRODUCED).
Needs: jsonargparse only.
"""
import warnings

warnings.simplefilter("ignore")
import jsonargparse
from jsonargparse import ArgumentParser, set_parsing_settings


def parse(exclusive):
    p = ArgumentParser(exit_on_error=False)
    group = p.add_mutually_exclusive_group() if exclusive else p.add_argument_group("g")
    group.add_argument("--name", type=str)
    group.add_argument("--count", type=int)
    try:
        return f"OK {p.parse_args(['--name=x'])}"
    except Exception as e:
        return str(e).strip().splitlines()[0]


print("jsonargparse", jsonargparse.__version__)
off = parse(exclusive=True)
set_parsing_settings(unset_sentinel=True)
normal, exclusive = parse(exclusive=False), parse(exclusive=True)
print("  setting off, exclusive group:", off)
print("  setting on,  normal group:   ", normal)
print("  setting on,  exclusive group:", exclusive)
ok = off.startswith("OK") and normal.startswith("OK")
print("RESULT:", "REPRODUCED" if ok and not exclusive.startswith("OK") else "NOT REPRODUCED")
