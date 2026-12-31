"""yarn.lock may hold packages from npm only, each under its own name and with a checksum.

Yarn 3 believes what the file says: with a forged entry it loads any address.
"""

import re
import sys

NPM = re.compile(r"(@?[^@]+)@npm:\d+\.\d+\.\d+[\w.+-]*")
# Yarn's own patch for TypeScript, and this project itself
PATCH = re.compile(
    r"(typescript)@patch:typescript@npm%3A[\d.]+#~builtin<compat/typescript>"
    r"::version=[\d.]+&hash=\w+"
)
SELF = "jupyterlab-shadcn-theme@workspace:."
# Yarn 3 never writes a checksum for programs that fit only one system
NO_CHECKSUM = "@rspack/binding-"


def problem(entry):
    head = entry.split("\n")[0]
    fields = dict(re.findall(r'^  (\w+): "?([^"\n]+)"?$', entry, re.M))
    resolution = fields.get("resolution", "")
    if not (head.startswith('"') and head.endswith('":')):
        return "unusual form"
    if resolution == SELF:
        return None
    match = NPM.fullmatch(resolution) or PATCH.fullmatch(resolution)
    if not match:
        return "not from npm"
    name = match[1]
    for key in head[1:-2].split(", "):
        # an alias like "string-width-cjs@npm:string-width@^4.2.0"
        key = re.sub(r"^([\w-]+)-cjs@npm:\1@", r"\1@", key)
        if not key.startswith(name + "@"):
            return "another package under this name"
    if "checksum" not in fields and not name.startswith(NO_CHECKSUM):
        return "no checksum"
    return None


entries = [
    e
    for e in open(sys.argv[1], encoding="utf-8").read().split("\n\n")
    if e.strip() and not e.startswith(("# ", "__metadata:"))
]
bad = [(e.split("\n")[0], p) for e in entries if (p := problem(e))]
for head, reason in bad:
    print(f"{reason}: {head}")
print(f"{len(entries)} entries, {len(bad)} wrong")
sys.exit(bool(bad) or len(entries) < 100)
