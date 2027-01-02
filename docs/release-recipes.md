---
title: Release and publication recipes
created: 2026-07-30
updated: 2027-01-02
---

# Release and publication recipes

## The order of every release

```text
protected fast CI
  -> Release Please
  -> immutable release tag and commit
  -> hosted quality/build jobs
  -> package registries
  -> official MCP Registry
  -> GitHub release assets and attestations
```

Heavy work runs only for a release. If you retry by hand, you must name a release that
Release Please already made. A retry can't make up its own version.

## Rust binary

1. `release-please.yml`
2. `hosted-rust-release.yml` or `hosted-rust-platform-release.yml`
3. `github-release.yml`
4. optional `npm-trusted-publish.yml` for an npm launcher
5. optional `mcp-registry-publish.yml`

If a one-line installer or an npm launcher downloads the release files, add `install-contract.yml` to your fast
checks.

## Python package

1. Release Please
2. `hosted-python-package-release.yml` for pure Python wheel/sdist
3. `hosted-python-wheels.yml` for native x86_64 wheels
4. publish to PyPI with trusted publishing
5. publish to the MCP Registry once the package is visible on PyPI
6. add the files and proof of origin to the GitHub release

## Node, pnpm, or Bun

1. Release Please
2. the hosted web build and checks, if you ship a web app
3. `npm-trusted-publish.yml`
4. publish to the MCP Registry once the package is visible on npm
5. put it on Pages or in a container, if you use those

## Container

`hosted-container-release.yml` builds one `linux/amd64` candidate, pushes it under
a tag for that commit, tests and scans that exact digest, and then gives that
digest the release tag.

## Incus image

`hosted-incus-image.yml` checks out the release, runs your repo's own pinned
scripts for setup, checks, build and test, writes an SBOM (a list of what is inside) and
checksums, and keeps the exact image folder. The complete workflow in
`templates/callers/incus-image-release.yml` publishes it through
`github-release.yml`.

## Unraid plugin

`unraid-plugin-validate.yml` checks the `.plg` file, scripts, URLs, version and checksums
in your fast checks. For a release, call the hosted `unraid-plugin-ci.yml` to
package the files and write checksums, then `unraid-plugin-release.yml` to check them again
and attach them to the existing release.

## Anything else

Use `hosted-release-command.yml` for a build that only one product needs. Your repo still decides the command,
the artifact name, the release and the order of what is published after it.

Examples are a browser extension or a desktop app.
Incus images and Unraid plugins have their own workflows, because several of our
repos build, test and check them in the same way.

## MCP

The full conformance tests run only for a release, because they may start a real server
and try the whole protocol. Publish the packages
before you run `mcp-registry-publish.yml`, because the official registry checks that
anyone can download them.
