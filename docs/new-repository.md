---
title: New repository setup
created: 2026-07-30
updated: 2027-01-02
---

# New repository setup

Do these 5 steps in order. [Set up a repo](bootstrap.md) explains the script and lists its files.

## 1. Add the workflows

```bash
~/workspace/workflows/scripts/bootstrap.sh rust ~/workspace/example
```

Read the new workflows and change the commands and paths that don't fit your repo. They call this library at the commit you have now.

## 2. Set up Actions

- Add your own runner labels to `.github/actionlint.yaml`.
- Turn on Dependabot for `github-actions`.
- Make the default `GITHUB_TOKEN` permissions read-only.
- Require approval for pull requests from all outside collaborators.
- Allow GitHub's own actions, and only the other actions used here.
- Protect the one job that sums up all checks, not the single jobs that only run for some files.

## 3. Add secrets and environments

Add only the secrets that your kind of project uses. Keep publishing secrets in protected environments, not in the normal repo secrets.

## 4. Set up releases

Add `release-please-config.json` and `.release-please-manifest.json`. Heavy workflows must use the tag and SHA that Release Please gives them. A manual retry must prove that it names a release that Release Please made.

## 5. Check that it works

- A pull request that changes code runs the fast jobs you expect.
- A change to docs only skips those jobs on purpose, and the final check is still green.
- A newer push cancels the older pull request run.
- Runs on main and for releases are never cancelled.
- Release and install files that run don't mention ARM or QEMU.
- Code that nobody reviewed can't reach the publishing environments.
