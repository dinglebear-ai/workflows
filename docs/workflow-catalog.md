---
title: Workflow catalog
created: 2026-07-30
updated: 2027-01-02
---

# Workflow catalog

This page explains every workflow in the library. [catalog.json](../catalog.json) is the list that counts
if the two differ.

## Calling a reusable workflow

```yaml
jobs:
  rust:
    permissions:
      contents: read
      packages: read
    uses: dinglebear-ai/workflows/.github/workflows/fast-rust.yml@0123456789abcdef0123456789abcdef01234567
    with:
      test-command: cargo nextest run --workspace --locked
    secrets: inherit
```

Rules:

- use a full 40-character commit SHA;
- set the job's permissions in your own workflow;
- pass only commands that are written in your repo;
- decide in your repo when it runs, which paths matter, and which one required job sums up all checks;
- keep the order of your own artifacts and publishing in your repo.

`marketplace-ci.yml` keeps both caches on by default, so that older callers still work.
If your marketplace holds only manifests and has no Python dependency file, no npm lock file
or neither, pass `enable-python-cache: false`, `enable-node-cache: false`, or
both. The check and install commands still run. Only the setup actions'
caches are skipped.

If your check needs a marketplace tool that runs on Node, install a pinned version of it with
`validation-setup-command`. It runs after Node and Python are
set up and before the check.

`fast-rust.yml` needs an action in your own repo, at `.github/actions/setup-rust-kache`, that sets up Rust
and Kache.

If your Rust repo also uses another language, prepare its locked packages with the `setup-command` of `fast-rust.yml`,
for example `uv sync --frozen`. It runs after the
toolchain and Kache are set up and before every Rust check. Pass an
exact `uv-version` if that command uses uv. Leave it empty if you only use Rust, and no
Python tools are installed.

## Choosing the runner

Fast workflows run on our own runners. Some repos use GitHub's runners for
everything, for example `labby` and `cortex`. They can still call these
workflows by naming the runner:

```yaml
    with:
      runner-labels-json: '"ubuntu-24.04"'
```

`codeql.yml`, `dependabot-automerge.yml`, `fast-node.yml`, `python-security.yml`,
`release-please.yml`, `repository-labeler.yml`, `rust-security.yml`, `secret-scan.yml`,
`stale.yml` and `toml-format.yml` accept it. The default is always one of our own pools, and
`scripts/validate.py` checks that.

## Inventory

| Workflow | Kind | Category | What it does |
|---|---|---|---|
| `cargo-publish.yml` | release | Rust | Verify and publish one immutable crates.io version |
| `codeql.yml` | fast | Security | Run one language-specific CodeQL lane |
| `dependabot-automerge.yml` | fast | Automation | Approve and auto-merge explicitly allowed Dependabot updates |
| `drift-monitor.yml` | fast | Automation | Run your command that checks whether another project or a schema has changed, and keep the result |
| `fast-bun.yml` | fast | TypeScript | Locked Bun audit, lint, typecheck, tests, optional build |
| `fast-go.yml` | fast | Go | Vulnerability, module, generation, vet, and unit checks |
| `fast-node.yml` | fast | TypeScript | Locked npm audit, lint, typecheck, tests, contracts; cache can be disabled and an optional Python toolchain can support mixed Node/Python projects |
| `fast-ops.yml` | fast | Operations | Actionlint, ShellCheck, Bash parsing, policy command |
| `fast-pnpm.yml` | fast | TypeScript | Locked pnpm audit, lint, typecheck, tests, contracts |
| `fast-python.yml` | fast | Python | Frozen uv sync, Ruff lint/format, ty typecheck, Pytest |
| `fast-rust.yml` | fast | Rust | Optional project setup, fmt, check, Clippy, targeted tests, MinIO kache |
| `fleet-contract.yml` | fast | Policy | Check the basics every repo must have: versions, metadata, docs, settings and no unwanted files |
| `fleet-policy.yml` | fast | Policy | Runner, action, permission, timeout, opt-in architecture, release policy, and gate wiring (no job may skip a required check silently) |
| `github-release.yml` | release | Release | Attest and attach exact artifacts to an existing release |
| `hosted-android-release.yml` | release | Android | Hosted release lint, tests, assembly, device evidence |
| `hosted-bun-web-release.yml` | release | TypeScript | Bun coverage, production build, performance, E2E |
| `hosted-ci-images-release.yml` | release | Container | Build, scan, and publish the three canonical CI images |
| `hosted-container-release.yml` | release | Container | Build, smoke, scan, and promote one amd64 digest |
| `hosted-go-release.yml` | release | Go | Build x86_64 Go archives and checksums |
| `hosted-incus-image.yml` | release | Incus | Hosted x86_64 image build, optional MinIO kache for Rust assembly, smoke, SBOM, and checksums |
| `hosted-python-package-release.yml` | release | Python | Build, verify, and trusted-publish wheel/sdist |
| `hosted-python-wheels.yml` | release | Python | Native x86_64 wheels on hosted Linux/macOS/Windows |
| `hosted-release-command.yml` | release | Release | Product command with exact hosted artifact retention |
| `hosted-rust-platform-release.yml` | release | Rust | Native Linux/macOS/Windows x86_64 Rust artifacts |
| `hosted-rust-release.yml` | release | Rust | Hosted Linux Rust artifact with MinIO kache |
| `hosted-web-release.yml` | release | TypeScript | npm/pnpm coverage, build, performance, browser E2E |
| `install-contract.yml` | fast | Policy | Installer and release-asset agreement |
| `marketplace-ci.yml` | fast | Marketplace | Structural validation and installation smoke with independently optional pip/npm caches |
| `mcp-conformance.yml` | release | MCP | Pinned official full MCP conformance evidence |
| `mcp-registry-publish.yml` | release | MCP | Canonical DingleBear identity and package validation, idempotent official Registry publication, and public active-state verification |
| `npm-trusted-publish.yml` | release | TypeScript | Pack, verify, and OIDC-publish exact npm tarball, including dependency-free packages without lockfiles |
| `pages-deploy.yml` | deployment | TypeScript | Build and deploy Pages with split permissions |
| `python-security.yml` | fast | Python | Audit a frozen dependency export |
| `release-please.yml` | fast | Release | Serialize Release Please and emit release identity |
| `repository-labeler.yml` | fast | Automation | Apply labels from caller-owned path rules |
| `repository-policy.yml` | fast | Policy | Required files, memory symlinks, tracked file size |
| `rust-coverage.yml` | fast | Rust | LCOV with overall and per-prefix floors; fails on missing data |
| `mcp-plugin-contract.yml` | fast | MCP | Check both clients without installing plugins or calling an MCP server |
| `hosted-mac-cli.yml` | release | Rust | Native Apple Silicon CLI archive and SHA-256, not notarization or publication |
| `rust-docs.yml` | fast | Rust | Workspace rustdoc with warnings denied |
| `rust-msrv.yml` | fast | Rust | Explicit minimum Rust validation |
| `rust-security.yml` | fast | Rust | cargo-deny policy |
| `secret-scan.yml` | fast | Security | Look for leaked keys in the whole Git history, without the paid key that the gitleaks action needs |
| `stale.yml` | fast | Automation | Mark and close stale issues and pull requests the same way everywhere |
| `synthetic-check.yml` | capability | Operations | Live check from a home internet connection |
| `system-integration.yml` | capability | Operations | Tests that need high privileges or special hardware |
| `toml-format.yml` | fast | Policy | Check that TOML files are valid and tidy, after an optional check of your own |
| `unraid-plugin-ci.yml` | release | Unraid | Hosted package, exact validation, checksums, and retention |
| `unraid-plugin-release.yml` | release | Unraid | Publish exact validated plugin bytes |
| `unraid-plugin-validate.yml` | fast | Unraid | Static plugin, manifest, and script contracts |

Workflows that only this repo uses:

- `validate-library.yml` checks this repo on GitHub's own Linux machines, so it can be fixed even when our runners are down;
- `manage-release.yml` runs Release Please for this repo;
- `publish-ci-images.yml` publishes images only from a GitHub release;
- `hosted-kache-canary.yml` fills the MinIO cache from one hosted runner after a push to the protected main branch.
  A second, fresh runner must then find the code in that cache.
  Kache 2.6.1 only reads the cache in manual and scheduled runs, so a manual
  run checks that the code compiles, without the shared keys;
- `runner-farm-acceptance.yml` proves that one chosen machine of ours can run a real GitHub Actions job.

## Profiles

A profile in `catalog.json` is a list of workflows that suit one kind of project. Nothing runs by itself.
Pick the ones your product needs. A Rust MCP server, for example,
usually uses the fast Rust checks, Rust security and docs, CodeQL, the hosted Rust release, the npm
launcher, the MCP conformance tests, the MCP Registry and GitHub
release files.
