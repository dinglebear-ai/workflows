---
title: Set up a repo
created: 2026-07-30
updated: 2027-01-02
---

# Set up a repo

The setup script gives a repo its checks, its release setup and the standard files that our repos share. It keeps the files you already have.

## Run it

You need Bash, curl, git, tar and a folder that is already a Git repo:

```bash
curl -fsSL https://raw.githubusercontent.com/dinglebear-ai/workflows/main/install.sh \
  | bash -s -- rust ~/workspace/example
```

The first word is the kind of project: `rust`, `python`, `node`, `pnpm` or `bun`.

The script looks up the newest commit of `main` and downloads exactly that version. Every workflow it adds calls that commit by its full SHA. To get the same result again later, name the commit:

```bash
curl -fsSL https://raw.githubusercontent.com/dinglebear-ai/workflows/main/install.sh \
  | WORKFLOWS_SHA=0123456789abcdef0123456789abcdef01234567 \
    bash -s -- rust ~/workspace/example
```

If you have a copy of this repo, run the script from there:

```bash
./scripts/bootstrap.sh rust ~/workspace/example
```

To see what it would do, to add only the GitHub Actions files, or to replace files:

```bash
./scripts/bootstrap.sh --dry-run rust ~/workspace/example
./scripts/bootstrap.sh --ci-only python ~/workspace/existing-service
./scripts/bootstrap.sh --force pnpm ~/workspace/example
```

`--force` replaces only the files that this script manages. It doesn't remove anything else.

## Files every repo gets

- `.editorconfig` and `.gitattributes`
- `.env.example`; each kind of project ignores real `.env` files
- `CLAUDE.md`, with `AGENTS.md` and `GEMINI.md` as links to it
- `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md` and `CODE_OF_CONDUCT.md`
- CODEOWNERS, a pull request template, a private contact for security and a bug template
- `docs/index.md`, which says what goes in the plans, sessions, specs, contracts and reports folders
- Release Please config and a first `0.0.0` version file
- the runner labels for the Actions checker, and Dependabot for your language
- workflows for CI, repo rules and Release Please

## Files for each kind of project

| Kind | Extra files |
|---|---|
| Rust | Rust `.gitignore`, `rust-toolchain.toml`, `rustfmt.toml`, Cargo Dependabot |
| Python | Python `.gitignore`, pip Dependabot |
| Node | Node `.gitignore`, `.npmrc`, npm Dependabot |
| pnpm | pnpm `.gitignore`, strict `.npmrc`, npm Dependabot |
| Bun | Bun `.gitignore`, `.npmrc`, npm Dependabot |

The script doesn't make a `Cargo.toml`, `pyproject.toml` or `package.json`. Make those with your language's own tool. A general one would soon be out of date.

Python projects use uv for installing and locking, Ruff for lint and format, ty for type checks and Pytest for tests. Add them to your locked development group:

```bash
uv add --dev ruff ty pytest
```

The workflow then runs `uv sync --frozen`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run ty check` and `uv run pytest -q`. If your group has another name, change the sync command.

## What to do next

1. Read every new file before you commit it.
2. Replace the placeholder README and project description.
3. In a repo that already has releases, put the version of the latest real GitHub release in `.release-please-manifest.json` instead of `0.0.0`.
4. Add `RELEASE_PLEASE_TOKEN`, or a GitHub App token that can start the release workflows.
5. Add only the publishing environments and secrets that you use.
6. Change the GitHub settings below.
7. Run the new CI and rules workflows once, then make their `CI` and `Policy` jobs required.

## Settings to change on GitHub

The script doesn't change GitHub settings or upload secrets. You do that yourself:

- Give Actions read-only permissions by default.
- Require approval for workflows from outside collaborators.
- Limit the runner group to approved repos.
- Merge by squash, with a linear history.
- Delete branches after merging.
- Turn on secret scanning, push protection and private vulnerability reports.
- Protect the publishing environments.
- Require the jobs that sum up all checks (`CI` and `Policy`), not the single jobs that only run for some files.
- Turn off Wiki and Projects unless you use them.

## Installer for a program

[`templates/installers/rust-binary-install.sh`](../templates/installers/rust-binary-install.sh) is a ready-made one-line installer for a Rust program. It:

- lets people choose the repo, version, mirror and install folder
- supports only Linux on x86_64
- downloads over HTTPS and tries again if that fails
- checks the published SHA-256 file
- refuses an archive that holds anything besides the program
- never depends on a redirect from an old owner name

Copy it to `scripts/install.sh`. Keep a small `install.sh` at the top of your repo for the public raw GitHub address, and run the included asset test in your fast checks.
