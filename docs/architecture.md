# Tools Adapter Node — Architecture and Security Contract

## 1. Purpose

SpineAnimator/tools-adapter is an auxiliary infrastructure repository that provides a public, static catalogue of tool adapters and their integration evidence. It is the discovery and documentation edge for SA adapters; it is not the execution plane.

Canonical source of truth for SA architecture, ownership, security and acceptance remains SA-WIKI. Implementation truth remains in each owning source repository.

## 2. Responsibility boundaries

| Plane | Responsibility | This repository |
|---|---|---|
| Discovery | List adapter IDs, public descriptions, compatibility and evidence links | Owns static registry |
| Documentation | Link capability contracts, runbooks and acceptance gates | Publishes public metadata only |
| Execution | Run Spine CLI, render PSD, process project archives, invoke provider APIs | Not implemented here |
| Control plane | Identity, authorization, tenant policy, dispatch, quotas and audit | Not implemented here |
| Artifact plane | Private uploads, source files, project ZIPs, generated assets | Not implemented here |

The static Pages site must never be used as an authentication boundary or as a source of privileged runtime status.

## 3. Registry semantics

Each entry must have a stable ID, name, concise description, status, integration state, source repository and documentation URL. Status vocabulary:

- proposed: design only.
- contract-documented: interface and boundaries documented; implementation not implied.
- implemented: source implementation exists and relevant tests pass.
- deployed: provider confirms deployment.
- healthy: authenticated health probe succeeded recently.
- e2e-verified: correlated real transaction and artifact receipt passed.
- blocked, unknown, retired: explicit non-ready states.

Never promote a record based on repository existence, a green mock test or a successful Pages deployment.

## 4. Target adapter contract

When a real adapter is implemented, it should expose a versioned contract equivalent to:

- describeCapabilities()
- health() — authenticated, bounded, dependency-aware readiness
- estimate(task) — resource/quota estimate with observation time and expiry
- submit(task, idempotencyKey)
- status(taskId)
- fetchArtifact(taskId, artifactId) — authorized bounded stream or short-lived reference
- cancel(taskId)
- audit(taskId) — provenance and redacted execution evidence

Normalize lifecycle states to pending, accepted, running, succeeded, failed, cancelled, expired and unknown.

## 5. SA-Marge relationship

SA-Marge is listed as a documented integration target because its local agent has a native Spine CLI adapter path and asset/atlas orchestration. This registry does not currently drive SA-Marge runtime behavior: no registry fetch, discovery protocol or adapter invocation is implemented in SA-Marge.

Before a runtime connection is added, define:
1. Versioned manifest schema and signature/provenance strategy.
2. Explicit capability allowlist and compatibility range.
3. Authenticated discovery endpoint or pinned manifest delivery.
4. Tenant/project authorization and artifact access policy.
5. Idempotency, retries, deadlines and cancellation semantics.
6. Audit correlation from SA job ID to adapter execution and artifact hashes.
7. Contract tests and real Spine Editor 4.3.26 acceptance.

## 5a. Adjacent browser PSD intake

The registry also lists `psd-to-spine-browser`, owned by [SpineAnimator/scripts-psd-2-spine](https://github.com/SpineAnimator/scripts-psd-2-spine). That tool owns browser-local PSD/PSB intake and ag-psd parsing. Its separate Pages E2E evidence proves URL retrieval and PSD parsing only; it does not make this catalogue an execution service, does not connect SA-Marge to the manifest, and does not prove a target ZIP was accepted by Spine Editor 4.3.26. The source repository and SA-WIKI remain authoritative for implementation and acceptance evidence.

## 6. Security requirements

- No secrets, credentials, private keys, cookies, license material or signed URLs in this repository or Pages output.
- No customer PSD/PSB files, .spine projects, private libraries or generated project archives.
- Any future execution adapter must run outside the public static site, authenticate every request, validate strict schemas, cap payload sizes and timeouts, enforce least privilege and redact audit output.
- Public GitHub Actions jobs and artifacts are public unless access controls prove otherwise.
- No arbitrary command execution exposed through a public endpoint.
- RemoteView remains mandatory for remote device management/diagnostics and must follow the canonical RemoteView Wiki-first policy. This repository does not bypass or replace RemoteView.

## 7. Publication and verification

The Pages workflow builds the static site from main using public GitHub-hosted runners. A successful workflow run proves publication only; it does not prove adapter runtime health.

As of 2026-12-22, the repository initially contained only a 15-byte placeholder README and the Pages URL returned HTTP 404. Static source and a Pages workflow were added. Workflow run 51001945049 succeeded, and follow-up run 51002203886 succeeded after adding static fallback cards. The live page and JSON manifest were fetched successfully after the second deployment. This verifies static publication only, not adapter runtime readiness.

## 8. Change control

Any change to adapter IDs, schemas, status semantics, security boundaries or SA-Marge integration must update this repository and the relevant SA-WIKI document in the same change set. Runtime implementation remains in the owning repository. SA-WIKI records the cross-repository contract and evidence.
