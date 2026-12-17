# SSOJet OpenAPI Specification

[![Validate spec](https://github.com/ssojet/openapi-spec/actions/workflows/validate.yml/badge.svg)](https://github.com/ssojet/openapi-spec/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

OpenAPI 3.0.3 description of the public SSOJet REST API (v1).

| | |
|---|---|
| Spec file | [`spec/openapi.json`](spec/openapi.json) |
| Raw URL | `https://raw.githubusercontent.com/ssojet/openapi-spec/main/spec/openapi.json` |
| Base URL | `https://api.ssojet.com/api/v1` |
| API reference | https://api-docs.ssojet.com |
| Docs | https://ssojet.com/docs |

## What you can do with it

- Generate an API client in any language with [OpenAPI Generator](https://openapi-generator.tech) or a similar tool.
- Import it into Postman, Insomnia or Bruno.
- Validate requests and responses in your tests.
- Give it to an AI coding assistant so it knows the real API.

The spec covers the public API: users, tenants and their members, roles, permissions, invitations, directories (SCIM, read-only), the IT admin portal, SSO connections, webhooks (including the format and signatures of webhook deliveries, under `x-webhooks`), the audit event log, and passwordless login.

## Authentication

Management endpoints take a bearer token from the OAuth 2.0 client credentials grant of a machine-to-machine application, plus your `client_id`:

```bash
TOKEN=$(curl -s https://api.ssojet.com/api/v1/oauth2/token \
  -H 'Content-Type: application/json' \
  -d '{"grant_type":"client_credentials","client_id":"'$CLIENT_ID'","client_secret":"'$CLIENT_SECRET'","scope":"sys_owner"}' \
  | jq -r .access_token)

curl -s "https://api.ssojet.com/api/v1/users?client_id=$CLIENT_ID&limit=10" -H "Authorization: Bearer $TOKEN"
```

The spec's description covers scopes, errors, rate limits and pagination.

## Contributing

Spec changes go through a pull request. Every PR runs three checks. The first two need only Python 3:

```bash
python3 scripts/validate.py        # structure: JSON, $refs, operationIds, path parameters
python3 scripts/check_routes.py    # coverage: every management route is documented
npx @redocly/cli lint spec/openapi.json
```

`scripts/check_routes.py` compares the spec with `scripts/management-routes.txt`, the list of management routes the API server registers. Every route in it must be documented, or listed with a reason in `scripts/route-exclusions.txt`; an operation the list does not contain fails too. When the server's routes change, update the list in the same PR. You can also pass any other route dump (`METHOD /path` per line) as an argument.

## Support

Questions: support@ssojet.com
Security issues: see the [security policy](https://github.com/ssojet/.github/blob/main/SECURITY.md).

## License

MIT, see [LICENSE](LICENSE).
