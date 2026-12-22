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

The repository is a public static catalogue. The Pages workflow builds from `main`, validates the JSON registry and deploys the static site through GitHub Pages. Commit-specific publication evidence is available in the repository Actions history and the canonical SA-WIKI node record. The initial publication and follow-up deployments were successful; later catalogue changes continue to trigger this workflow.

The registry lists the independent browser PSD intake tool as implemented with browser Pages E2E evidence. This does not claim a generated target ZIP or native Spine Editor acceptance. The SA-Marge entry remains a documented integration target only; SA-Marge does not fetch this manifest at runtime. No provider-adapter execution runtime is implemented or connected by this catalogue.

## Registered browser PSD intake

- `psd-to-spine-browser` points to [scripts-psd-2-spine](https://github.com/SpineAnimator/scripts-psd-2-spine) and its [published Pages tool](https://spineanimator.github.io/scripts-psd-2-spine/).
- The status covers browser-side PSD/PSB parsing and the deployed URL-import regression. Planner/Exporter production transaction and native Spine Editor 4.3.26 acceptance remain separate gates.
- The tools-adapter catalogue does not proxy files, invoke the tool, or consume its API.

## Local preview

Open index.html directly in a browser. The page reads adapter-registry.json from the same directory.

## Security

- Public files contain only non-sensitive metadata and public links.
- Never commit tokens, private keys, cookies, signed URLs, Spine license material, customer PSD/PSB files or private project archives.
- Runtime adapters must authenticate requests server-side, enforce least privilege, validate schemas and payload limits, use idempotency and emit redacted audit records.
- Static Pages content is not an authorization mechanism and must never expose privileged health or operational endpoints.
