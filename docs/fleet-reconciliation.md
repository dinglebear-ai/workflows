---
title: Which repo uses what
created: 2026-07-30
updated: 2027-01-02
---

# Which repo uses what

## Scope and result

On 2026-07-30 we counted 117 workflow files in 22 repos
outside `dinglebear-ai/workflows`. The library had 44 reusable
workflows that day, enough for every kind that repeated. [`catalog.json`](../catalog.json) has the
list as it is now.

This doesn't mean that 117 files become 117 files here. Each repo still
decides when its workflows run, which paths matter, how its own jobs depend on each other,
who may start them, and which one job sums up all checks. The table shows what
moves to this library and what stays in the repo on purpose.

## What each repo uses

| Repo | Files | Moves to this library | Stays in the repo |
|---|---:|---|---|
| `aurora` | 4 | fast pnpm/Bun, Android release, container release, Release Please, synthetics | monorepo path classifier and web/Android gate |
| `axon` | 12 | fast Rust/TypeScript, CodeQL, Android/container/platform release, hosted release command, Release Please, system integration | component release graph, Claude bot authorization, session-log automerge, live Qdrant/RAG topology; retire redundant auto-tag |
| `ci-runner-farm` | 4 | fast ops, Unraid plugin validate/package/release, Release Please, hosted release command | upstream-fork compatibility and self-contained `.plg` assembly contract |
| `connexin` | 2 | fast Node/Go, hosted Go release, npm publish, GitHub release | helper/product artifact composition |
| `cortex` | 4 | fast Rust/npm, security/docs/install contract, container/platform release, Release Please | MCP live integration and exact multi-artifact graph |
| `dendrite` | 1 | marketplace CI, repository policy | marketplace inventory inputs |
| `filestash` | 1 | fast Node/Go, container release, GitHub release | upstream fork policy and product SBOM graph |
| `incus-web` | 1 | fast Node, hosted Incus image, GitHub release | Incus web/product commands and deployment destination |
| `labby` | 7 | all fast language/ops lanes, labeler/stale/drift, MCP conformance, Android/container/platform/Incus release | trusted classifier, Windows/custom palette graph, upstream API semantics |
| `lavra` | 3 | fast Bun, Pages, npm publish, install contract | macOS compatibility matrix and release visibility probe |
| `rapprise` | 4 | fast Rust/npm, security/install, container/platform release, Release Please | installer package composition and MCP-specific order |
| `rarcane` | 7 | fast Rust/npm, CodeQL/MSRV/security, Dependabot, container/platform release | template validation and artifact staging |
| `rgotify` | 3 | fast Rust/npm/install, platform release, npm publish, Release Please | exact binary/npm handoff |
| `rtailscale` | 3 | fast Rust/npm/install, platform release, npm publish, Release Please | exact binary/npm handoff |
| `runifi` | 4 | fast Rust/npm, security/install, container/platform release, Release Please | exact binary/npm handoff |
| `rytdl` | 6 | fast Rust/npm, CodeQL/security, container/platform release, npm/GitHub publish | MCPB packaging and live media tests |
| `soma` | 13 | fast Rust/Node/Go, rustdoc/MSRV/security, CodeQL, native wheels, container/platform release, conformance, drift, Release Please | 34-crate classifier, Codex schema semantics, rmcp release issue policy |
| `synapse` | 7 | fast Rust/npm/web, CodeQL/MSRV/security, Dependabot, container/platform release | live workflow integration and template contract |
| `unraid` | 19 | fast Python/Rust/Node/ops, native wheels, PyPI/crates/npm/MCP publication, container, Unraid plugin, drift, release liveness | monorepo component dispatch, `.plg` compatibility, Incus/Codex/MCP product assembly |
| `yarr` | 10 | fast Rust/npm/ops, CodeQL/MSRV/security, Dependabot, container/platform release, Unraid plugin, Release Please | media-service integration, failure notification, component release order |
| `jmagar/young-office` | 1 | fast Node and repository policy | application governance command; repository-scoped runner registration |
| `zfs` | 1 | fast ops and system integration with `ci-cap-zfs` | privileged fixture setup and aggregate test summary |

## The exception: young-office

`young-office` belongs to `jmagar` on purpose, not to `dinglebear-ai`. Its
own runners must be registered directly with
`jmagar/young-office` and picked by labels in that repo's workflows. They must not
be registered with the `dinglebear-ai` organization or be reachable through its runner
pool. The repo may still call the workflows here, because they are public. That doesn't make it
part of the organization.

## Added after the first round

The first version of the library didn't have these. Now it
does:

- Dependabot auto-merge;
- pull-request labeler;
- closing stale issues and pull requests;
- a check that another project or a schema hasn't changed;
- a check that the installer and the release files match;
- rules for the repo and its community files;
- Rust documentation;
- native Python wheels;
- a release command of your own on GitHub's machines;
- the release of the CI images.

## What stays out of the library

- sorting changes by path, and the required job that sums up all checks;
- deciding what Claude or GitHub bots may do;
- Release Please fixes for one component;
- how live services are connected, and their keys;
- releases that must stay compatible with the project a repo was forked from;
- release files whose exact names other programs depend on;
- what notifications say and who gets them.

These stay small workflows in each repo that call the shared steps. One workflow
here that runs any command would put all the risk in one place, and nobody could rely on what it does.

## Moving a repo over

The library covers every kind of workflow that repeated. Moving the repos is
separate work. Each caller must be rewritten, pinned, reviewed, run
on the real runner pools and protected before its old workflow is
deleted.
