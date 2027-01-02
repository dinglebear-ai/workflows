---
title: Incus image workflow contract
created: 2026-07-30
updated: 2027-01-02
---

# Incus image workflow contract

Building an Incus image is heavy work. It runs only for an
existing release, on GitHub-hosted Linux x86_64, and never on our own
runners.

## Reusable workflow

`hosted-incus-image.yml` does the steps that are the same for every image:

1. check out the exact release tag or commit;
2. run your repo's own script that installs pinned tools;
3. check the definitions and scripts;
4. build and export the image;
5. test the exported image under throwaway Incus names;
6. write a list of what is inside (an SBOM, in SPDX JSON);
7. write and check `SHA256SUMS`;
8. keep that exact folder as a workflow artifact.

The complete workflow for your repo is
[`templates/callers/incus-image-release.yml`](../templates/callers/incus-image-release.yml).
It publishes the kept files through `github-release.yml`, which adds GitHub's
proof of origin (attestations) and attaches the exact files to the existing release.

## Scripts your repo brings

Your repo needs 4 scripts that can be run:

| Script | What it does |
|---|---|
| `scripts/ci/setup-incus-builder.sh` | Install exact Incus and distrobuilder versions and check the versions or checksums |
| `scripts/ci/validate-incus-image.sh` | Check the shell scripts and the distrobuilder YAML, and reject architectures that aren't supported |
| `scripts/ci/build-incus-image.sh` | Export the x86_64 metadata/rootfs pair into `dist/` |
| `scripts/ci/smoke-incus-image.sh` | Import, start, test, stop and delete a throwaway instance with its own name |

The setup script is yours on purpose, because our products get
distrobuilder in different ways. Whichever way you choose must pin a
version and check a release checksum. A snap without a fixed version, or a package that moves, is
not good enough for a release.

If your image compiles Rust, you may set `enable-kache: true`, pass a
product-specific `kache-manifest-key`, and pass on `KACHE_S3_ACCESS_KEY` and
`KACHE_S3_SECRET_KEY`. The workflow turns on kache only after
your setup command, so that command must install the Rust
toolchain you need. Without Rust, leave it off. Then you need no
Kache secrets.

## What ends up in `dist/`

You may name the files in `dist/` as you like, but it must contain only the
release image, its metadata and provenance, and the evidence you want to publish.
The workflow adds:

- `image.spdx.json`;
- `SHA256SUMS`.

The test script must import and use the exact files that were exported. It must use
aliases, instances and profiles of its own for each run, and clean them up with a trap, so that a
failed run can't break the next try.

## Use it in your repo

1. copy the caller template to `.github/workflows/incus-image-release.yml`;
2. replace `__WORKFLOWS_SHA__` with the reviewed full commit SHA;
3. add the four scripts above;
4. make sure that Release Please creates the release;
5. grant the publish job `contents`, `attestations`, and `id-token` write
   permissions as shown in the template;
6. protect your normal fast checks separately.

Don't start the image build from pull requests, pushes to main, a schedule or other
tags. The fast checks look at the scripts and definitions without building the
image.
