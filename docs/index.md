---
title: Documentation
created: 2026-07-30
updated: 2027-01-02
---

# Documentation

This repo holds the GitHub Actions workflows that the Dinglebear repos share, and the script that sets up a
new repo.

## Start here

| Page | What it tells you |
|---|---|
| [Architecture](architecture.md) | What your repo does, what this library does, and how a release runs |
| [Workflow catalog](workflow-catalog.md) | Every workflow, which one to pick, and how to call it |
| [Runner pools](runner-pools.md) | Which label sends a job to which runner |
| [Set up a repo](bootstrap.md) | The setup command, the files it adds, and what to do next |
| [New repository setup](new-repository.md) | The same as a short checklist |
| [CI images](containers.md) | Ready-made tools for Rust, Python and TypeScript jobs |
| [Incus images](incus-images.md) | How to build, test and publish an Incus image |
| [Unraid plugins](unraid-plugins.md) | How to check, package and release an Unraid plugin |
| [Release recipes](release-recipes.md) | The release steps for each kind of project |
| [Security](security.md) | Who may do what, and how the runners stay safe |
| [Repository contract](repository-contract.md) | What every repo must have, and how it is checked |
| [Which repo uses what](fleet-reconciliation.md) | How the workflows our repos had in July 2026 map to this library |
| [Maintenance](maintenance.md) | How to change this library, update the repos that use it, and go back |

[`catalog.json`](../catalog.json) lists the workflows for scripts. The first workflows for a new repo are
in [`starters/`](../starters/), and its other standard files are in
[`bootstrap/`](../bootstrap/).
