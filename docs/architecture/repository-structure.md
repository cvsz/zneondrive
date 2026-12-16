# Repository Structure and Ownership

**Status:** Proposed repository organization contract  
**Applies to:** `cvsz/zneondrive`  
**Compatibility rule:** This document describes boundaries; it does not authorize moving stable paths, changing runtime contracts, or deleting data.

## 1. Repository model

zNeonDrive is a modular monorepo. Keep independently buildable/runtime domains separated while retaining one coordinated product, design system, and release evidence set.

| Path | Responsibility | Primary validation |
|---|---|---|
| `game/` | Unreal Engine 5.8 gameplay client, Editor and dedicated-server targets; assets and project config | UE source/installed build, automation, cook/package and packaged E2E |
| `services/game-api/` | Go durable service plane, HTTP API, domain logic, PostgreSQL store and migrations | `go test`, integration tests, `go vet`, build, migration and contract tests |
| `src/zneondrive/` | Dependency-light Python reference oracle for stable domain/contract behavior | Python unit tests and Go/Python parity vectors |
| `design/catalog/` and `design/schemas/` | Canonical stable content IDs, machine-readable catalogs and schemas | Design/catalog/schema validators |
| `web/` | Web frontend and static application assets | Frontend tests, security checks and Web Stack integration |
| `deploy/` and root `compose.yaml` | Deployment manifests, reverse-proxy and local stack configuration | Compose config, config/security validation and deployment tests |
| `tools/` | Cross-platform developer/operator tooling and evidence validators | Static tests, shell checks and platform-specific validation |
| `tests/` | Cross-domain regression, contract and integration test harnesses | Python discovery plus domain-specific test runners |
| `docs/adr/` | Accepted architecture and security decisions | ADR review; changes linked from affected implementation/docs |
| `docs/` | Product, architecture, operations, security and release documentation | Documentation/link validator and checklist reconciliation |
| `client/` | Client-facing briefs, demos, QA and commercial hand-off material | Content review; no runtime dependency |
| `assets/` and `demo/` | Public presentation assets and offline demo | Asset attribution and demo validation |
| `.github/` | CI, security automation, issue/PR templates and ownership policy | Workflow syntax, least-privilege review and required checks |

## 2. Dependency direction

The intended dependency direction is:

1. Stable contracts and machine-readable catalogs define identifiers and payload semantics.
2. Python reference code acts as a comparison oracle; it is not a production authority.
3. Go/PostgreSQL owns durable account, progression, inventory, build, quest and race records.
4. Unreal dedicated servers own real-time gameplay simulation and submit validated outcomes to the Go service.
5. Unreal clients render/predict and submit intent; they do not authoritatively grant durable value.
6. Web and operator tools consume documented service/control surfaces; they must not bypass authentication or data-authority boundaries.

Avoid circular imports, duplicate canonical IDs, direct client access to PostgreSQL/Redis, and a second source of truth for durable state.

## 3. Placement rules

- Put Go runtime code, migrations and Go-specific tests under `services/game-api/`; do not create a second root-level Go service.
- Put Unreal project source, targets, config and content under `game/`; keep engine installations, generated intermediates, build products and secrets outside Git.
- Put reusable cross-platform scripts and validators under `tools/`; isolate OS-specific scripts under `tools/windows/` or `tools/linux/`.
- Put cross-domain regression tests under `tests/`; keep tests tightly coupled to one service next to that service when the existing Go test layout requires it.
- Put deployment-specific configuration under `deploy/`; keep `compose.yaml` at the root as the documented local developer entry point unless an ADR approves a compatibility migration.
- Put canonical content in `design/catalog/` and schemas in `design/schemas/`; documentation may explain but must not silently redefine stable IDs.
- Put architecture/security changes behind an ADR in `docs/adr/` before changing a stable boundary.
- Keep root files limited to repository-wide entry points and policies (for example README, Makefile, license, contribution, governance and security documents).

## 4. Safe migration policy

The current repository contains legacy Windows helper files whose Git paths include a Windows drive-letter prefix. They are not valid root-level project entry points. PR [#111](https://github.com/cvsz/zneondrive/pull/111) proposes removing those unsafe legacy files and consolidating maintained Windows tooling under `tools/windows/`, with tests under `tests/windows/` and a dedicated Windows workflow.

Do not delete or overwrite an installed Unreal Engine tree, package, database volume, or user data as part of repository cleanup. Tooling must stage downloads/extraction, verify an independently obtained SHA-256 digest, reject existing destinations by default, and require explicit operator action for host-level installation.

Moves of stable paths must include:
- an inventory of references in workflows, scripts, docs and external consumers;
- compatibility wrappers or a documented migration when callers may depend on the old path;
- regression coverage for the new location and safe failure behavior;
- a PR with before/after tree evidence and rollback instructions.

Do not combine broad directory moves with runtime behavior, schema, API or gameplay changes.

## 5. Build and release boundaries

| Domain | Local entry point | Release evidence required |
|---|---|---|
| Repository/design | `make lint`, `make test-reference` | CI logs and immutable commit SHA |
| Go service | `make go-test go-vet go-build` | PostgreSQL/Redis integration and API contract results |
| Unreal | `make client-build`, `make game-server-build` | Real UE 5.8 Client and dedicated Server build artifacts |
| Unreal packaging | `make package-all-linux` | Successful cook/package logs, artifact checksums and clean install/recovery test |
| Full integration | Runtime-specific integration targets | Packaged Unreal↔Go bootstrap, ticket redemption, reconnect and gameplay E2E |
| Deployment | Compose and deployment validators | Production-equivalent configuration, ingress/security evidence and rollback |
| Recovery | PostgreSQL restore/DR runbooks | Verified restore, failover/fencing, measured and accepted RPO/RTO |

A successful documentation/design CI job does not prove Go runtime, Unreal compilation, packaging, gameplay, production ingress, backup custody or disaster recovery.

## 6. Change ownership and governance

- Follow root and nested `AGENTS.md` instructions.
- Keep PRs focused on one subsystem or one coherent migration.
- Require independent review by `policedbc` according to the repository's governance policy.
- CODEOWNERS only becomes an enforceable gate when GitHub branch protection/rulesets require code-owner approval.
- Never self-approve, bypass required checks, force-push shared branches, commit secrets, or merge based on a green unrelated workflow.
- Update README, architecture docs, ADRs, ROADMAP and IMPLEMENTATION-CHECKLIST only when implementation and validation evidence support the status change.

## 7. Current limitations

This contract is a proposed map and placement policy, not proof that every directory already conforms. In particular:
- legacy root-level Windows paths remain on `main` until PR #111 is reviewed and merged;
- CODEOWNERS and required-check enforcement remain subject to GitHub repository administration;
- real UE 5.8 builds, packages, packaged Unreal↔Go E2E, production gameplay, production ingress and production DR remain separate release gates.

The migration is complete only when the relevant PRs are independently reviewed, required CI passes, references are updated, and the resulting tree is verified on the target commit.
