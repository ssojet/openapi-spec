#!/usr/bin/env python3
"""Check that the management API routes and spec/openapi.json agree.

    python3 scripts/check_routes.py                 # the checked-in route list
    python3 scripts/check_routes.py routes.txt ...  # any other route dump

A route file has one route per line, `METHOD /path [handler]`; `#` starts a
comment. Only management routes are checked: users, tenants (with members,
roles, invitations, directories, admin sessions and the portal link), roles,
permissions, SSO connections, directories, webhooks and events.

Fails when:
  - a management route is neither documented nor listed in
    scripts/route-exclusions.txt;
  - an excluded route is documented after all (stale exclusion);
  - with the checked-in list only: the spec documents a management operation
    that the list does not contain (a route that was removed or renamed).

Paths match with parameter names ignored. A dump without the /account mount
prefix still matches: /connections/{id} is accepted for /account/connections/{id}.
Standard library only.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SPEC = os.path.join(ROOT, "spec", "openapi.json")
DEFAULT_ROUTES = os.path.join(HERE, "management-routes.txt")
EXCLUSIONS = os.path.join(HERE, "route-exclusions.txt")

METHODS = {"GET", "PUT", "POST", "DELETE", "PATCH"}
MANAGEMENT = {"users", "tenants", "roles", "permissions", "connections", "events", "directory"}


def norm(path):
    """Strip /api/v1, drop parameter names, drop a trailing slash."""
    if path.startswith("/api/v1/"):
        path = path[len("/api/v1"):]
    path = re.sub(r"\{[^}]*\}", "{}", path)
    return path.rstrip("/") or "/"


def is_management(path):
    segs = [s for s in norm(path).split("/") if s]
    if segs and segs[0] == "account":
        segs = segs[1:]
    if not segs:
        return False
    if segs[0] in MANAGEMENT:
        return True
    if segs[:2] == ["project", "webhooks"]:
        return True
    # /account/{tenantId}/directory/...
    return segs[0] == "{}" and len(segs) > 1 and segs[1] == "directory"


def read_routes(path):
    routes = []
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 2 or parts[0].upper() not in METHODS | {"OPTIONS", "HEAD"}:
                sys.exit(f"{path}:{n}: expected `METHOD /path`, got: {line}")
            if parts[0].upper() in METHODS:
                routes.append((parts[0].upper(), parts[1], " ".join(parts[2:])))
    return routes


def candidates(method, path):
    p = norm(path)
    keys = [(method, p)]
    if not p.startswith("/account/"):
        keys.append((method, "/account" + p))
    return keys


def main(argv):
    files = argv or [DEFAULT_ROUTES]
    authoritative = not argv

    spec = json.load(open(SPEC, encoding="utf-8"))
    documented = {}
    for path, item in spec.get("paths", {}).items():
        for method in item:
            if method.upper() in METHODS:
                documented[(method.upper(), norm(path))] = path

    excluded = {}
    for method, path, reason in read_routes(EXCLUSIONS):
        excluded[(method, norm(path))] = (path, reason)

    errors = []
    seen = set()
    checked = skipped = 0
    for f in files:
        for method, path, _ in read_routes(f):
            if not is_management(path):
                continue
            keys = candidates(method, path)
            if any(k in seen for k in keys):
                continue
            seen.update(keys)
            if any(k in documented for k in keys):
                checked += 1
            elif any(k in excluded for k in keys):
                skipped += 1
            else:
                errors.append(f"not documented and not excluded: {method} {path} ({os.path.relpath(f, ROOT)})")

    for key, (path, reason) in sorted(excluded.items()):
        if key in documented:
            errors.append(f"excluded but documented, remove it from route-exclusions.txt: {key[0]} {path}")

    if authoritative:
        for (method, p), path in sorted(documented.items()):
            if is_management(p) and (method, p) not in seen:
                errors.append(f"documented but not a registered route: {method.upper()} {path}")

    if errors:
        print(f"FAIL: {len(errors)} problem(s)")
        for err in errors:
            print(" -", err)
        return 1
    print(f"OK: {checked} management routes documented, {skipped} excluded")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
