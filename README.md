<p align="center"><img src="assets/brand/banner.png" width="880" alt="workflows"></p>

# dinglebear-ai/workflows

These GitHub Actions workflows check, build and release the Dinglebear repos. Each one is written once here, and the other repos call it instead of keeping their own copy.

The repo also has a setup script that gives a new repo its checks, release setup and standard files in one go. Everything is public, so you can call the workflows from your own repo too. Most of the fast checks expect your own runners, the machines that run GitHub Actions jobs, with the [labels below](#runner-labels).

## Set up a repo

Run this with the kind of project and the folder of your Git repo:

```bash
curl -fsSL https://raw.githubusercontent.com/dinglebear-ai/workflows/main/install.sh \
  | bash -s -- rust ~/workspace/my-new-repo
```

You can pick one of these:

- `rust`
- `python`
- `node`
- `pnpm`
- `bun`

The script adds:

- the checks that run on every pull request, and the repo rules
- Release Please, which prepares your releases
- community and security files
- `CLAUDE.md`, with links to it for other AI agents
- a docs folder, Dependabot and the usual settings for your language

It keeps files you already have unless you add `--force`. Each workflow it adds points at one exact commit of this repo, so nothing changes until you update it. [Set up a repo](docs/bootstrap.md) lists every file and what to do next.

## Call one workflow

Add a job like this to a workflow in your repo. Replace the long number with the full commit SHA you want to use:

```yaml
jobs:
  ci:
    uses: dinglebear-ai/workflows/.github/workflows/fast-rust.yml@0123456789abcdef0123456789abcdef01234567
    with:
      check-command: cargo check --workspace --all-targets --all-features --locked
    secrets: inherit
```

Your job must grant every permission that the workflow needs, because GitHub never lets a called workflow have more than its caller. Release jobs often need `id-token: write`, `packages: write`, `security-events: write` or `contents: write`.

`fast-rust.yml` also needs an action in your own repo, at `.github/actions/setup-rust-kache`, that sets up Rust and its build cache.

## What's in it

There are 50 workflows you can call, and 5 that only this repo uses. [`catalog.json`](catalog.json) lists them all for scripts, and the [workflow catalog](docs/workflow-catalog.md) explains each one.

### Fast checks

These run on pull requests.

- **Rust:** format, check, Clippy, chosen tests, the kache build cache, cargo-deny, test coverage, and an optional oldest supported Rust version.
- **Python:** locked uv install, Ruff lint and format, ty type checks, Pytest and pip-audit.
- **TypeScript and Node:** npm, pnpm and Bun versions with locked installs, audits, lint, type checks, tests, contract checks and optional fast builds.
- **Go:** module checks, generated files that are out of date, vet, tests and govulncheck.
- **CodeQL:** one language and one runner pool per call.
- **Shell:** actionlint, ShellCheck, `bash -n` and your own rule checks.
- **Plugins:** marketplace checks, and Claude and Codex plugin packaging.
- **Secrets:** a scan of the whole Git history for leaked keys.
- **Repo care:** repo rules, TOML files, labels, stale issues, Dependabot, installer checks, Rust docs, and a check that something outside the repo hasn't changed.
- **Live checks:** a small test from a home internet connection.

### Builds and releases on GitHub's machines

- Rust for Linux, and for Linux, macOS and Windows on x86_64. The workflow for all three uses kache 2.6.1 with GitHub's own cache, no keys and a 10 GB limit.
- A command-line program for Macs with Apple silicon.
- Go archives for x86_64.
- Python packages, and native x86_64 wheels, published to PyPI without a stored password.
- npm packages, also without a stored password.
- crates.io packages.
- Web apps with Bun, npm or pnpm: coverage, production build, speed and browser tests.
- Android release checks with results from test devices.
- amd64 containers: build, quick test, security scan, parts list (SBOM), proof of origin, and the release tag.
- GitHub release files with proof of origin.
- GitHub Pages.
- Incus images: build, quick test, SBOM, checksums and publishing.
- Unraid plugins: fast checks, packaging and release.
- Your own release command, for a product that fits none of these.
- 3 scanned images with the tools for Rust, Python and TypeScript jobs.

### MCP servers

MCP is the standard that gives AI apps new tools.

- The official MCP conformance tests at a fixed version, with the results kept.
- Publishing to the official MCP Registry under the `dinglebear.ai` domain.
- A check before publishing that the npm, PyPI or OCI package is public.
- A check that the name starts with `ai.dinglebear/` and that the repo, domain, version and description (at most 100 characters) are right. If one is wrong, nothing is published.
- Publishing twice does no harm, and the workflow checks afterwards that the public entry is active.

### Release steps

- Release Please decides each version, and a release keeps it.
- Releases run one after another and are never cancelled halfway.
- The build gets the exact tag and commit of the release.

## Rules that always hold

- Fast Linux checks run on our own runners, with exactly one `ci-pool-*` label, unless your repo asks for [GitHub's runners](docs/workflow-catalog.md#choosing-the-runner).
- Heavy release work runs only from a verified release, and only on GitHub's machines.
- Builds are for x86_64. The one exception is `hosted-mac-cli.yml`, for Macs with Apple silicon. A repo that ships ARM files must say so with `allow-arm64`.
- Full checks may move to a better moment, but nobody drops them to save time.
- Actions from other projects are pinned to a full 40-character commit SHA.
- Jobs get the fewest permissions that work, don't keep the checkout key, install from lock files and have a time limit. A newer push cancels the older pull request run.
- A release is built once. What was checked is exactly what gets published.
- Repos that call these workflows pin a full commit SHA. `@main` and tags that move are not allowed.

## Runner labels

Every fast job picks one pool:

| Label | Work |
|---|---|
| `ci-pool-rust` | Fast Rust checks |
| `ci-pool-python` | Fast Python checks |
| `ci-pool-typescript` | Fast npm, pnpm, Bun and web checks |
| `ci-pool-go` | Fast Go checks |
| `ci-pool-ops` | Small shell, YAML, rule and metadata jobs |
| `ci-pool-jvm` | Optional fast Gradle and Android debug jobs |
| `ci-pool-system` | Tests that need deep access to the system, its kernel or its services |
| `ci-pool-residential-egress` | Live checks from a home internet connection |

Extra labels say what a runner has. They go with a pool and never replace it: `residential-egress`, `ci-cap-zfs`, `ci-cap-docker`, `ci-cap-kvm` and `ci-cap-gpu`.

This repo checks itself on GitHub's machines. That way it can still be fixed when our own runners are down.

## Rust build cache

Rust jobs use kache, a cache that keeps compiled code. Each runner has its own copy, and they share one S3 storage at `https://s3.tootie.tv`, in the bucket `kache`.

Set these for your organization:

| Kind | Name |
|---|---|
| Variable | `KACHE_S3_ENDPOINT` |
| Secret | `KACHE_S3_ACCESS_KEY` |
| Secret | `KACHE_S3_SECRET_KEY` |

Give the key only the `ListBucket`, `GetObject` and `PutObject` rights on that bucket. Set a rule on the bucket that deletes old files, because kache never does.

A shared cache doesn't mean that every build gets faster. The compiler, target, profile, features, linker flags, Cargo config and system libraries must all match. A release build doesn't reuse code from a debug or check build.

- `fast-rust.yml` and `hosted-rust-release.yml` are set up for the shared storage. Without its keys, `fast-rust.yml` uses only the runner's own cache.
- `hosted-incus-image.yml` uses it only if you turn it on, for images that compile Rust.
- `hosted-kache-canary.yml` tests the cache. Pull requests build without the shared keys. Runs on `main` save and reuse code in a folder made for that run, so old cache files can't affect the test.

## Set up publishing

Create a protected GitHub environment for each place you publish to:

- `npm`
- `pypi`
- `crates-io`
- `mcp-registry-publish`
- `github-pages`

Limit each one to the default branch and release tags. Where publishing can't be undone, ask for a reviewer if you can.

| To publish to | Add these secrets |
|---|---|
| crates.io | `CRATES_IO_TOKEN` |
| The official MCP Registry, as the owner of `dinglebear.ai` | `MCP_PRIVATE_KEY` |
| A container registry | `REGISTRY_USERNAME`, `REGISTRY_TOKEN` |

npm and PyPI need no secret, because GitHub signs in for you (OIDC).

## Check a plugin, release for the Mac

Start from the [example for a Rust MCP server](templates/callers/portable-rust-mcp.yml). Replace the SHA placeholder with a commit of this repo that you have reviewed, and change the plugin, program and coverage paths.

- The plugin check looks at the packaging, not at signing in. To test that the server answers, pass a command that works offline.
- Coverage runs on the Rust pool. Each important part of the code can have its own minimum.
- Use the Mac job only for releases. It runs on GitHub's Apple silicon machines and makes an archive and a checksum. The program is not signed or notarized by Apple. Publish those exact files after all checks pass.
- After publishing to npm, the workflow waits until the package is visible. It doesn't publish again.

## Update the repos that use this

1. Change and check this repo.
2. Merge to `main`.
3. Copy the full SHA of the new commit.
4. Update the `uses:` lines in the other repos in one reviewed change.
5. Wait until the required checks pass before you drop the old SHA.

Never move a tag to update the other repos. With a fixed SHA, anyone can see which version a repo really runs.

## Read more

- [All docs](docs/index.md)
- [Workflow catalog](docs/workflow-catalog.md): every workflow and what it does
- [Which repo uses what](docs/fleet-reconciliation.md): a count from July 2026 of 117 workflows in our repos
- [Set up a repo](docs/bootstrap.md): new and existing repos
- [Images for CI jobs](docs/containers.md)
- [Incus images](docs/incus-images.md)
- [Unraid plugins](docs/unraid-plugins.md)
- [Security](docs/security.md): who may do what
- [Releases](docs/release-recipes.md): the steps for each kind of project
- [Maintenance](docs/maintenance.md): updates and going back

## What's in each folder

```text
.github/workflows/   the workflows
bootstrap/           standard files for every repo and for each language
images/              images for Rust, Python and TypeScript jobs
starters/            first workflows for a new repo
templates/           complete examples for callers, installers and checks
scripts/             setup and checking tools
tests/               tests for this repo
docs/                how it all works
catalog.json         list of workflows and project kinds
```

## Check your changes

```bash
python -m pip install PyYAML==6.0.2
python scripts/validate.py
python -m unittest discover -s tests -v
actionlint -config-file .github/actionlint.yaml
shellcheck install.sh scripts/*.sh images/smoke.sh
./scripts/test-images.sh
```

`validate.py` fails if it finds:

- a workflow that isn't in `catalog.json`
- an action that isn't pinned
- missing permissions or time limits
- a checkout that keeps its key
- event or input text put straight into a shell command
- ARM builds where they aren't allowed
- a fast job on GitHub's machines, or a release job on ours

## Useful pages elsewhere

- [GitHub reusable workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations)
- [GitHub secure use](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions)
- [MCP Registry GitHub Actions guide](https://github.com/modelcontextprotocol/registry/blob/main/docs/modelcontextprotocol-io/github-actions.mdx)
- [Official MCP conformance suite](https://github.com/modelcontextprotocol/conformance)
- [Cargo publishing](https://doc.rust-lang.org/cargo/reference/publishing.html)

## License

Original Dinglebear-authored portions of this project are licensed under [AGPL-3.0-only](LICENSE). Separate commercial licensing is available for organizations that need terms outside the AGPL. Third-party material remains under its original license. See [LICENSING.md](LICENSING.md).
