---
title: Runner pools
created: 2026-07-30
updated: 2027-01-02
---

# Runner pools

A runner is a machine that runs GitHub Actions jobs. Every fast Linux job picks exactly one pool of runners.
Extra labels narrow the choice. They don't replace a pool.

| Pool | What it is for |
|---|---|
| `ci-pool-rust` | Rust format, check, Clippy, targeted tests, rustdoc, dependency policy |
| `ci-pool-python` | uv sync, lint, typecheck, targeted Python tests |
| `ci-pool-typescript` | npm, pnpm, Bun, frontend lint/typecheck/unit tests |
| `ci-pool-go` | Go module, generation, vet, vulnerability, and unit checks |
| `ci-pool-ops` | YAML/shell/policy, metadata, labeler, stale, drift, lightweight synthetics |
| `ci-pool-jvm` | Optional fast Gradle and debug Android work, if there is a machine for it |
| `ci-pool-system` | Tests with high privileges: system, services, kernel, ZFS, KVM or containers in containers |
| `ci-pool-residential-egress` | Live checks from a home internet connection |

The extra labels are:

- `residential-egress`
- `ci-cap-zfs`
- `ci-cap-docker`
- `ci-cap-kvm`
- `ci-cap-gpu`

Examples:

```yaml
runs-on: ci-pool-rust
```

```yaml
runs-on: ci-pool-system
```

A repo that runs everything on GitHub's runners passes
`runner-labels-json` to the fast workflows that accept it. See
[Choosing the runner](workflow-catalog.md#choosing-the-runner).

Heavy release jobs never use these pools. They run on GitHub-hosted
Linux, Windows or macOS runners, after the release has been verified.

Pool labels keep the queues apart. They don't make anything safer. For that there are runner
groups, lists of allowed repos, approval for forks, pinned actions, small token
permissions and the planned check that lets only the owner use our runners.
