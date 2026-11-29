# Security policy

Version 0.1.x is experimental. Security fixes target the latest release.

Report vulnerabilities privately through the repository's GitHub **Security →
Report a vulnerability** page when private reporting is enabled. If unavailable,
open an issue asking the maintainer for a private reporting channel without
including sensitive details or exploit material.

The CLI imports the requested Python module and executes its import-time code.
Only generate catalogs from projects you trust. Schema references are handled by
jsonschema; use self-contained schemas when processing untrusted definitions.
