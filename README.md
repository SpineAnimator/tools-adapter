# SpineAnimator Tools Adapter Node

Public, static infrastructure catalogue for the SpineAnimator toolchain.

- Repository: https://github.com/SpineAnimator/tools-adapter
- Pages target: https://spineanimator.github.io/tools-adapter/
- Canonical engineering documentation: https://github.com/SpineAnimator/SA-wiki
- Registry manifest: adapter-registry.json
- Architecture and security boundaries: docs/architecture.md

## Responsibility

This repository is the auxiliary adapter catalogue and public discovery surface. It records adapter identities, capability contracts, compatibility, evidence and integration state for SA tools. It is deliberately not a privileged execution service.

It does not store credentials, run customer workloads, proxy private artifacts or execute arbitrary commands. A registry entry is not proof that a provider is healthy.

## Current status

The repository was initialized with a placeholder README. The Pages URL initially returned HTTP 404. The static catalogue was subsequently published successfully by workflow run 51001945049; the latest static-fallback revision was published by run 51002203886. The public page and JSON manifest were fetched successfully after deployment.

No provider adapter runtime is implemented or connected by this scaffold. The SA-Marge entry is a documented integration target only; SA-Marge does not fetch this manifest at runtime yet.

## Local preview

Open index.html directly in a browser. The page reads adapter-registry.json from the same directory.

## Security

- Public files contain only non-sensitive metadata and public links.
- Never commit tokens, private keys, cookies, signed URLs, Spine license material, customer PSD/PSB files or private project archives.
- Runtime adapters must authenticate requests server-side, enforce least privilege, validate schemas and payload limits, use idempotency and emit redacted audit records.
- Static Pages content is not an authorization mechanism and must never expose privileged health or operational endpoints.
