#!/usr/bin/env python3
"""Sanity checks for spec/openapi.json. Standard library only."""
import json
import sys

SPEC = "spec/openapi.json"
METHODS = {"get", "put", "post", "delete", "patch", "options", "head"}
errors = []

try:
    spec = json.load(open(SPEC, encoding="utf-8"))
except Exception as exc:  # noqa: BLE001
    sys.exit(f"FAIL: {SPEC} is not valid JSON: {exc}")

if not str(spec.get("openapi", "")).startswith("3."):
    errors.append("`openapi` must be a 3.x version")
for key in ("info", "paths", "servers"):
    if not spec.get(key):
        errors.append(f"missing top-level `{key}`")

schemas = spec.get("components", {}).get("schemas", {})
op_ids, ops = {}, 0


def resolves(ref):
    """True when a local `#/...` reference points at something in the spec."""
    if not ref.startswith("#/"):
        return True  # external references are not checked
    node = spec
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            return False
        node = node[part]
    return True


def walk(node, where):
    if isinstance(node, dict):
        for key, val in node.items():
            if key == "$ref" and isinstance(val, str):
                if not resolves(val):
                    errors.append(f"broken $ref {val} in {where}")
            else:
                walk(val, where)
    elif isinstance(node, list):
        for val in node:
            walk(val, where)


for path, item in spec.get("paths", {}).items():
    if not path.startswith("/"):
        errors.append(f"path must start with '/': {path}")
    for method, op in item.items():
        if method not in METHODS:
            continue
        ops += 1
        where = f"{method.upper()} {path}"
        if not op.get("responses"):
            errors.append(f"no responses: {where}")
        oid = op.get("operationId")
        if not oid:
            errors.append(f"missing operationId: {where}")
        elif oid in op_ids:
            errors.append(f"duplicate operationId {oid}: {where} and {op_ids[oid]}")
        else:
            op_ids[oid] = where
        declared = {p["name"] for p in op.get("parameters", []) if p.get("in") == "path"}
        for name in [seg[1:-1] for seg in path.split("/") if seg.startswith("{")]:
            if name not in declared:
                errors.append(f"path param {{{name}}} not declared: {where}")
        walk(op, where)

for section in ("components", "x-webhooks"):
    walk(spec.get(section, {}), section)

if errors:
    print(f"FAIL: {len(errors)} problem(s)")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print(f"OK: {len(spec['paths'])} paths, {ops} operations, {len(schemas)} schemas")
