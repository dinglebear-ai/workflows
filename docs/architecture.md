---
title: Architecture
created: 2026-07-30
updated: 2027-01-02
---

# Architecture

## Two layers

The workflow in your repo is the caller. It decides when to run, which paths matter, which commands to
run, and which one job sums up all checks. Branch protection is yours too.

The reusable workflows here do the steps that repeat: installing tools, caches,
permissions, picking the runner, checks, packaging, proof of origin (attestations) and
publishing.

The split is needed because a reusable workflow on GitHub can't decide when its caller runs,
and can't become a required check in branch protection by itself.

## Trust model

The library is public so that public and private repos can call it. Public
doesn't mean that it changes under you: callers use a full commit SHA that somebody reviewed.

The caller gives the commands and secrets. Commands are trusted settings of the
repo, never text from a user or an event. Each reusable workflow copies
a command into an environment variable before it runs it.

Fast jobs run on our own runners. These keep their disks between jobs and have high privileges, so a job
runs there only after the repo's usual checks of who started it and from which fork. Heavy release and
publishing jobs run on clean GitHub-hosted machines.

An extra check that lets only the owner use our runners is planned and not built yet.
Once it exists, every job on our runners must list a GitHub-hosted authorization job under `needs`,
and the rule check must reject callers that leave it out.

## Version model

`main` is work in progress. The version a caller really uses
is the exact commit SHA in its `uses:` line. Releases and changelogs
may group changes for people to read, but callers never depend on a tag that moves.

## Rust cache model

Our private Linux runners use Kache, a cache for compiled code, in the same way for every repo:

- Each runner on the Tootie server has its own local store (L1) of 80 GiB. The Dookie server has a
  separate one of 100 GiB.
- The only shared store is the MinIO S3 prefix `s3://kache/rust`.
- The old NFS cache is gone. Nothing mounts it, copies it or falls back to it.
- Runners keep the Kache settings of their host and run one supervised
  daemon. Dookie runs one daemon under its user's systemd.
- Jobs without the private S3 profile use only the local store. They must not make up a
  shared folder of their own or overwrite the host's settings.

The reasons, the proof from the move and what it means day to day are in
[ADR 0001](./adr/0001-kache-minio-single-remote.md).

## Release graph

```text
fast protected gate
  -> Release Please on main
  -> immutable release tag and SHA
  -> hosted quality/build jobs
  -> package registries
  -> official MCP Registry
  -> GitHub release assets and attestations
```

Packages must be published before the MCP Registry entry, because the
official registry checks that the packages exist.
