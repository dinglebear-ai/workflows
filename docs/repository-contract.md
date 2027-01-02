---
title: Repository contract
created: 2026-07-30
updated: 2027-01-02
---

# Repository contract

`fleet-contract.yml` checks the basics that every repo must have, apart from its
build and test jobs. It runs on `ci-pool-ops`, checks out your repo
and one exact commit of this library, and runs the checker from
that commit.

## Profiles

The supported profiles are `rust`, `python`, `node`, `go`, and `ops`. All
profiles check these:

- links next to each tracked `CLAUDE.md` (`AGENTS.md` and `GEMINI.md`);
- no secrets or unwanted files in Git;
- the right organization name in links;
- installers and packages for x86_64 only, unless you set `allow-arm64`;
- every key in `.env.example` is used somewhere in the repo;
- `title`, `created` and `updated` at the top of tracked `docs/**/*.md` files.

The Rust profile also checks:

- Rust 1.99.1 with Rustfmt and Clippy;
- edition 2024 for every package;
- lints that come from the workspace, and the first set of rustdoc rules;
- exact `rmcp`, `rmcp-macros`, and `schemars` pins matching `Cargo.lock`;
- the same description in Cargo, the README, npm and the MCP manifest, where they exist.

## Use it in your repo

The `policy.yml` that the setup script adds calls this check at the same
commit SHA as the other rule checks. Branch protection must require its `Policy` job,
which sums them up.

Other repos must pass that same full SHA as
`implementation-ref`. GitHub fills the `github`
context of a called workflow with the caller's data, so `github.workflow_sha` can't tell which version of
this library runs.

Run the check yourself before you open a pull request:

```bash
python ~/workspace/workflows/scripts/fleet_contract.py check \
  --repo . \
  --profile rust
```

Fix what it finds instead of adding an exception for your repo. If all our repos need
an exception, add it to this library, with tests and a clear note on
where it ends.
