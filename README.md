# SSOJet OpenAPI Specification

[![Validate spec](https://github.com/ssojet/openapi-spec/actions/workflows/validate.yml/badge.svg)](https://github.com/ssojet/openapi-spec/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

OpenAPI 3.0 description of the public SSOJet REST API (v1).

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

The spec covers the public API only: tenants, users, roles, permissions, invitations, directories (SCIM) and passwordless login.

## Contributing

Spec changes go through a pull request. A check runs `scripts/validate.py` on every PR. You can run it locally with Python 3 and no extra packages:

```bash
python3 scripts/validate.py
```

It checks that the file is valid JSON, that every `$ref` resolves, that every operation has an `operationId` that is unique, and that path parameters are declared.

## Support

Questions: support@ssojet.com
Security issues: see the [security policy](https://github.com/ssojet/.github/blob/main/SECURITY.md).

## License

MIT, see [LICENSE](LICENSE).
