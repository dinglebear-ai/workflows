<p align="center"><img src="assets/brand/banner.png" width="880" alt="workflows"></p>

# dinglebear-ai/workflows

Canonical GitHub Actions workflows for the dinglebear-ai fleet and new
repositories.

This public repository is the source of truth for reusable CI, release,
publishing, MCP, security, deployment, and policy workflows. Repositories call
these workflows directly at an immutable full commit SHA. They do not copy and
then independently maintain the implementation.

## Non-negotiable policy

- Fast Linux validation runs on the self-hosted runner farm with one explicit
  `ci-pool-*` scheduling label.
- Heavy release work runs only from a verified release and only on
  GitHub-hosted x86_64 runners.
- No workflow builds, packages, downloads, publishes, or advertises ARM output.
- Full checks move to the correct trigger; they are not silently deleted to
  improve speed.
- External actions use full 40-character commit SHAs.
- Permissions are least privilege, checkout credentials are not persisted,
  installs are locked, jobs have timeouts, and pull-request runs cancel when
  superseded.
- Release jobs build once, validate the exact result, and publish those bytes or
  that digest.
- Callers pin this repository to a full commit SHA. `@main` and moving version
  tags are forbidden.

## Quick start

Bootstrap a new checkout with the complete repository floor:

```bash
curl -fsSL https://raw.githubusercontent.com/dinglebear-ai/workflows/main/install.sh \
  | bash -s -- rust ~/workspace/my-new-repo
```

Available starters:

- `rust`
- `python`
- `node`
- `pnpm`
- `bun`

The installer resolves `main` to a full commit before downloading the bootstrap
kit and embeds that immutable SHA in every caller. It installs CI, policy,
Release Please, community/security files, agent-memory symlinks, documentation
layout, Dependabot, and profile-specific repository defaults. It refuses to
overwrite existing files unless `--force` is supplied. See
[`docs/bootstrap.md`](docs/bootstrap.md).

A direct caller looks like:

```yaml
jobs:
  ci:
    uses: dinglebear-ai/workflows/.github/workflows/fast-rust.yml@0123456789abcdef0123456789abcdef01234567
    with:
      check-command: cargo check --workspace --all-targets --all-features --locked
    secrets: inherit
```

GitHub reusable-workflow permissions can only stay the same or become more
restrictive through a call chain. The caller job must grant every permission
the called workflow needs, especially `id-token: write`, `packages: write`,
`security-events: write`, or `contents: write` for release jobs.

## Workflow catalog

[`catalog.json`](catalog.json) is the machine-readable inventory and profile
map. The library currently contains 44 reusable workflows plus three internal
control-plane workflows.

### Fast CI

- Rust: fmt, check, Clippy, targeted tests, kache, cargo-deny, optional MSRV.
- Python: frozen uv sync, Ruff lint/format, ty type checking, Pytest, and
  pip-audit.
- TypeScript/Node: npm, pnpm, and Bun variants with locked installs, audits,
  lint, typecheck, tests, contracts, and optional fast builds.
- Go: module verification, generation drift, vet, tests, and govulncheck.
- CodeQL: one language/pool per call.
- Shell/operations: actionlint, ShellCheck, `bash -n`, and policy commands.
- Marketplace/plugin validation and residential synthetics.
- Repository policy, labeler, stale lifecycle, Dependabot automation, installer
  contracts, rustdoc, and generic drift monitoring.

### Hosted release and deployment

- Rust Linux and native Linux/macOS/Windows x86_64 artifacts. The native platform
  release workflow uses pinned kache 2.6.1 with credentialless GitHub caching
  and a 10 GB local store budget.
- Go x86_64 archives.
- Python wheels/sdists and trusted PyPI publishing.
- npm trusted publishing.
- crates.io publishing.
- Bun/npm/pnpm web coverage, production builds, performance, and browser E2E.
- Android release checks and managed-device evidence.
- amd64 container build, smoke, scan, SBOM, provenance, and digest promotion.
- GitHub release assets and attestations.
- GitHub Pages.
- Incus image build, smoke, SBOM, checksums, and publication.
- Unraid plugin fast validation, hosted packaging, and release.
- Native x86_64 Python wheels and product-specific hosted release commands.
- Three scanned CI job images for Rust, Python, and TypeScript.

### MCP

- Pinned official MCP conformance suite with retained evidence.
- Official MCP Registry publication through canonical `dinglebear.ai` DNS ownership.
- Generic npm, PyPI, and OCI package visibility checks before publication.
- Fail-closed `ai.dinglebear/*` identity, repository, namespace, DNS-domain,
  version, and 100-character description validation.
- Duplicate-safe reconciliation plus public active-status/package verification.

### Release orchestration

- Release Please as the immutable release identity owner.
- Non-canceling release serialization.
- Exact tag/SHA handoff into hosted heavy workflows.

## Runner labels

Scheduling pools:

| Label | Work |
|---|---|
| `ci-pool-rust` | Rust fast CI |
| `ci-pool-python` | Python fast CI |
| `ci-pool-typescript` | npm, pnpm, Bun, frontend fast CI |
| `ci-pool-go` | Go fast CI |
| `ci-pool-ops` | tiny shell, YAML, policy, metadata, synthetics |
| `ci-pool-jvm` | optional fast Gradle/debug Android lane |
| `ci-pool-system` | privileged OS/kernel/service integration |

Capability labels supplement a pool and never replace it:
`residential-egress`, `ci-cap-zfs`, `ci-cap-docker`, `ci-cap-kvm`, and
`ci-cap-gpu`.

The workflow library validates itself on GitHub-hosted Linux as an explicit
control-plane exception. It must remain repairable when the self-hosted farm or
its labels are unavailable.

## Kache and MinIO

Rust workflows use private local kache stores with the shared S3-compatible
remote at `https://s3.tootie.tv`, bucket `kache`.

Required organization secrets:

- `KACHE_S3_ACCESS_KEY`
- `KACHE_S3_SECRET_KEY`

The MinIO identity must have only `ListBucket`, `GetObject`, and `PutObject`
rights on the kache bucket. The bucket needs a lifecycle policy because kache
does not evict remote objects.

A shared endpoint does not guarantee shared hits. Compiler, target, profile,
features, linker flags, Cargo config, and compatible system libraries must
match. Release artifacts do not reuse debug/check-profile objects merely
because they share a bucket.

`fast-rust.yml` and `hosted-rust-release.yml` always use the shared remote.
`hosted-incus-image.yml` can opt in when image assembly compiles Rust; its
default remains cache-free for generic Incus builds.

## Publishing environments

Create protected GitHub environments before enabling publication:

- `npm`
- `pypi`
- `crates-io`
- `mcp-registry-publish`
- `github-pages`

Restrict environments to the default branch and release tags. Add a required
reviewer for irreversible publishing where practical.

Required secrets vary by workflow:

- crates.io: `CRATES_IO_TOKEN`
- MinIO kache: `KACHE_S3_ACCESS_KEY`, `KACHE_S3_SECRET_KEY`
- MCP DNS ownership only: `MCP_PRIVATE_KEY`
- container registry: `REGISTRY_USERNAME`, `REGISTRY_TOKEN`

npm and PyPI use OIDC. DingleBear MCP Registry publication uses the
`dinglebear.ai` DNS proof and the `MCP_PRIVATE_KEY` repository secret.

## Updating callers

1. Change and validate this repository.
2. Merge to `main`.
3. Record the resulting full commit SHA.
4. Update caller `uses:` references through one reviewed fleet change.
5. Let branch protection prove the update before removing the old SHA.

Do not force-move a tag to update callers. Immutable SHA references make each
repository's effective workflow version auditable.

## Documentation

- [`docs/index.md`](docs/index.md) — documentation map
- [`docs/workflow-catalog.md`](docs/workflow-catalog.md) — all reusable shapes
- [`docs/fleet-reconciliation.md`](docs/fleet-reconciliation.md) — mapping of
  the 117 existing workspace workflows
- [`docs/bootstrap.md`](docs/bootstrap.md) — new and existing repo setup
- [`docs/containers.md`](docs/containers.md) — CI images
- [`docs/incus-images.md`](docs/incus-images.md) — Incus image contract
- [`docs/unraid-plugins.md`](docs/unraid-plugins.md) — Unraid plugin contract
- [`docs/security.md`](docs/security.md) — trust and permission boundaries
- [`docs/release-recipes.md`](docs/release-recipes.md) — publication graphs
- [`docs/maintenance.md`](docs/maintenance.md) — upgrades and rollback

## Repository layout

```text
.github/workflows/   reusable workflow implementations
bootstrap/           common and profile-specific repository defaults
images/              Rust, Python, and TypeScript CI images
starters/            event-owning caller workflows for new repositories
templates/           complete caller, installer, and contract templates
scripts/             bootstrap and validation tools
tests/               library contract tests
docs/                complete architecture and operating guidance
catalog.json         workflow and profile inventory
```

## Validation

```bash
python -m pip install PyYAML==6.0.2
python scripts/validate.py
python -m unittest discover -s tests -v
actionlint -config-file .github/actionlint.yaml
shellcheck install.sh scripts/*.sh images/smoke.sh
./scripts/test-images.sh
```

The validator fails on uncatalogued workflows, mutable actions, missing
permissions/timeouts, unsafe checkout credentials, direct event/input
interpolation into shell, forbidden architecture contracts, fast hosted jobs,
or self-hosted release jobs.

## Upstream references

- [GitHub reusable workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations)
- [GitHub secure use](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- [MCP Registry GitHub Actions guide](https://github.com/modelcontextprotocol/registry/blob/main/docs/modelcontextprotocol-io/github-actions.mdx)
- [Official MCP conformance suite](https://github.com/modelcontextprotocol/conformance)
- [Cargo publishing](https://doc.rust-lang.org/cargo/reference/publishing.html)

## License

Original Dinglebear-authored portions of this project are licensed under [AGPL-3.0-only](LICENSE). Separate commercial licensing is available for organizations that need terms outside the AGPL. Third-party material remains under its original license. See [LICENSING.md](LICENSING.md).

The hosted kache canary builds pull requests without shared cache credentials.
Trusted main runs seed and verify remote reuse in a version-and-run-specific
prefix, so prior key schemas cannot contaminate the probe.

## Portable verification and Mac releases

[Example caller](templates/callers/portable-rust-mcp.yml): replace the SHA placeholder
with a reviewed workflows commit and edit the plugin, binary and coverage paths.
The plugin contract checks packaging, not authentication; pass an offline smoke
command for actual protocol discovery. Coverage runs on the Rust pool, with a
separate floor for each critical prefix. Use the Mac archive job only for releases.
It runs on GitHub-hosted Apple Silicon and produces a CLI tarball and checksum,
not a signed or notarized application. Publish those exact files after all gates.
The npm publisher waits for registry visibility without repeating the publish.
