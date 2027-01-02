---
title: Security model
created: 2026-07-30
updated: 2027-01-02
---

# Security model

## Who trusts whom

A reusable workflow runs with the event, token and
secrets of the repo that calls it. Anyone can call the workflows here because the repo is public. That doesn't
give this repo access to anyone's secrets.

Callers pin a full commit SHA. With a branch or a tag that moves, a later change here
could do things with the caller's permissions that nobody there has reviewed.

## Our own runners

A job on a self-hosted runner may reach disks that outlive the job, the network, caches,
Docker or high privileges on the host. Pool labels only decide where a job runs,
not who may run it.

These are required:

- runner groups limited to approved repos;
- approval for outside collaborators, and limits for forks;
- no checkout of untrusted pull-request code in `pull_request_target`;
- no host Docker socket unless the repo is explicitly trusted;
- a `GITHUB_TOKEN` with the fewest permissions that work;
- actions from other projects pinned to a full SHA;
- runners that are thrown away after a job, where practical.

A check that lets only the owner use our runners is planned as a hard requirement and not built yet.
It must be a GitHub-hosted job that every job on our runners lists under `needs`.
A separate workflow can't stop a job in another workflow from
starting.

## Command inputs

The commands you pass are settings of your repo. They are copied into an
environment variable and run with `bash -euo pipefail -c`. Event data,
issue text, branch names, tags and dispatch text must never be put
directly into a shell program.

## Publishing

Publishing runs on clean GitHub-hosted runners and uses protected environments.
Prefer OIDC trusted publishing for npm and PyPI.

To publish to the MCP Registry under `ai.dinglebear/*`, we prove that we own the domain through DNS,
with the repository secret
`MCP_PRIVATE_KEY`. Before the workflow reads the key, the manifest must use the namespace
`ai.dinglebear`, the DNS proof `dinglebear.ai` and a `dinglebear-ai` repository URL.
Domains that only run services, such as `tootie.tv`, must
never be used as the publisher.

A release checks one artifact or digest and publishes exactly
that. Building it again for each place you publish to is forbidden.

## Container supply chain

- base images pinned to an exact amd64 digest;
- Linux amd64 build platform only;
- a security scan of the exact digest;
- a list of what is inside (SBOM) and proof of origin (provenance) from BuildKit;
- images pinned by digest in jobs that protect a branch;
- no packages of single projects in the shared images.

## Secrets

The setup files contain names of secrets, never their values. The setup script
doesn't read secrets on your machine or upload any. Don't add
`.env`, cloud keys, package tokens, private keys, or runner registration
tokens to this public repository.
