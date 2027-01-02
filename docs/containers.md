---
title: CI container images
created: 2026-07-30
updated: 2027-01-02
---

# CI container images

Our runners decide where a job runs. These images give the job its tools, in versions
that stay the same.

## Release images

| Image | Pinned versions |
|---|---|
| `ghcr.io/dinglebear-ai/workflows-ci-rust` | Rust 1.99.1, Clippy, rustfmt, cargo-nextest 0.9.140, cargo-deny 0.20.2, cargo-audit 0.22.2, kache 2.6.1 |
| `ghcr.io/dinglebear-ai/workflows-ci-python` | Python 3.14.6, uv 0.11.31, Ruff 0.16.0, ty 0.0.65, Pytest 9.1.1, pip-audit 2.9.0 |
| `ghcr.io/dinglebear-ai/workflows-ci-typescript` | Node 24.18.0, npm, pnpm 11.15.1, Bun 1.3.14 |

Base images are pinned to the exact digest of the official Linux amd64 image.
Builds ask only for `linux/amd64`, and a quick test refuses any other
architecture.

## Use in a caller

For checks that protect a branch, pin the image by its digest:

```yaml
jobs:
  test:
    runs-on: ci-pool-python
    container:
      image: ghcr.io/dinglebear-ai/workflows-ci-python@sha256:<digest>
    steps:
      - uses: actions/checkout@<full-action-sha>
        with:
          persist-credentials: false
      - run: uv sync --frozen
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run ty check
      - run: uv run pytest
```

The pool label, the image and the lock file each decide something else:

- the pool picks the machine and its filled caches;
- the image picks the system tools, compilers and package managers;
- your lock file picks your project's packages.

Don't use `latest` in a workflow that protects a branch. Release tags are handy when you
run an image by hand, but only a digest never changes.

## Cache mounts

The images leave out your project's packages on purpose. Set up the
runners to mount these cache folders:

| Image | Folders worth keeping |
|---|---|
| Rust | `/usr/local/cargo/registry`, `/usr/local/cargo/git`, a private kache local store |
| Python | `/root/.cache/uv`, `/root/.cache/pip` |
| TypeScript | `/root/.npm`, `/root/.local/share/pnpm/store`, `/root/.bun/install/cache` |

Kache's local store belongs to one runner. Only its S3 store
is shared between dookie, the other runners and GitHub's release
machines.

## Build and test locally

```bash
./scripts/build-images.sh
./scripts/test-images.sh
```

The local tags are `workflows-ci-{rust,python,typescript}:local`.

## Publish the images

`publish-ci-images.yml` runs only when a GitHub release is published. It calls
the hosted release workflow, builds all three images on GitHub-hosted Linux,
scans the exact digest it pushed, records where the image comes from and what is in it (provenance and SBOM),
and publishes release, commit and `latest` tags. An image exists on GHCR only after
a release of this library that includes its Dockerfile.

To update a tool, go through a normal review:

1. update the Dockerfile argument or pinned base manifest;
2. build and test all images locally;
3. merge after repository validation;
4. let Release Please create the release;
5. switch the callers to the new digest in a reviewed change.
