---
title: Unraid plugin workflow contract
created: 2026-07-30
updated: 2027-01-02
---

# Unraid plugin workflow contract

An Unraid plugin goes through two stages: fast checks of its source and manifest on the
ops pool, and for a release, packaging the `.txz` and publishing it on GitHub's machines.

## Reusable workflows

| Workflow | Runner | What it does |
|---|---|---|
| `unraid-plugin-validate.yml` | `ci-pool-ops` | Validate `.plg`, shell, XML, metadata, URLs, and source rules without building a package |
| `unraid-plugin-ci.yml` | GitHub-hosted x86_64 | Build once, check that exact package, write `SHA256SUMS` and keep the files for the release |
| `unraid-plugin-release.yml` | GitHub-hosted x86_64 | Download the files, check them again and attach exactly those to an existing release |

Complete workflows for your repo:

- [`templates/callers/unraid-plugin-ci.yml`](../templates/callers/unraid-plugin-ci.yml)
- [`templates/callers/unraid-plugin-release.yml`](../templates/callers/unraid-plugin-release.yml)

## What your repo needs

The templates expect:

- plugin sources below `unraid-plugin/`;
- `scripts/ci/validate-unraid-plugin.sh`;
- `scripts/ci/build-unraid-plugin.sh`;
- release output below `dist/unraid/`.

The fast checks should make sure that:

- all shell files can be read and pass ShellCheck;
- the XML and entities in the `.plg` can be read;
- package URLs point to the right `dinglebear-ai` repo;
- version, tag, package filename, and SHA-256 agree;
- no package name, path, URL or condition is for an architecture that isn't supported;
- default environment/config files contain no passwords or keys;
- install/remove scripts use safe absolute Unraid paths.

The packaging step on GitHub's machines should also:

- build the same `.txz` every time;
- check the archive's files, modes, owners and symlinks;
- check the checksums of the files inside;
- if you promise that anyone gets the same file from a build, build again under different umasks and compare
  the bytes;
- put the `.plg`, `.txz`, release metadata and provenance inputs into
  `dist/unraid/`.

The packaging workflow writes and checks `dist/unraid/SHA256SUMS`. The
publishing workflow downloads those files, checks them again, runs your release
check on only the downloaded files, and uploads exactly
those.

## Which release it is

The complete workflow starts only from a GitHub release that Release
Please made, and checks out its tag. Repos with several parts that use `unraid-vVERSION-BUILD`
must first prove that the tag points to the right commit and
that the release manifest names the same version and build. Put that
proof in your build or check script. Don't weaken the
shared workflow with several kinds of tags.

You may retry an existing release by hand. A retry must not make up its own
plugin version.
