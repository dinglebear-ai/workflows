---
title: Maintaining the workflow library
created: 2026-07-30
updated: 2027-01-02
---

# Maintaining the workflow library

## Change process

1. Create a focused branch.
2. Update workflow YAML, `catalog.json`, starters, setup files and docs
   together.
3. Run:

   ```bash
   python scripts/validate.py
   python -m unittest discover -s tests -v
   actionlint -config-file .github/actionlint.yaml
   shellcheck install.sh scripts/*.sh images/smoke.sh
   ```

4. Build and test the CI images when their tool versions change.
5. Merge only after the `validate` check passes.
6. Let Release Please create the release.

## Update the repos that use it

They use a full commit SHA of this library. To bring them a change:

1. record the new commit SHA;
2. update all `dinglebear-ai/workflows/...@<sha>` lines in the other repos in one reviewed
   change;
3. keep the old SHA available until all repos have moved;
4. check that the one job that sums up all checks is green in each repo;
5. go back to the old SHA if something got worse.

Don't move a tag instead.

## Don't break callers

Other repos depend on the inputs, outputs, required secrets, permissions, artifact names
and runners of a workflow. Adding an optional input is safe.
Removing or renaming an input, really changing a default command, or
asking for a new permission breaks callers and must be in the release notes.

## Dependabot

Dependabot suggests new SHAs for the actions we use. Read the action's release notes,
look for a new runtime and changed permissions, and read the diff. Don't merge a bot's
pull request only because the new SHA passes the syntax check.

## Update the images

The Dockerfiles name the exact base image and tool versions. When you update a base tag, look up the
official amd64 digest again, then build and test all
3 images. A build that passes is not enough. Check the
architecture and the tool versions of the result too.
