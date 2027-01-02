# Contributing

Every repo that calls these workflows feels a change here, so treat it like a change to a live system.

1. Create or claim a bead.
2. Add or change the workflow.
3. Update `catalog.json`, the docs and the starters when what callers see changes.
4. Give every new input a type and a safe default that always does the same.
5. Pin actions from other projects to a full commit SHA, with the version in a comment.
6. Run all the checks in the README.
7. Read the whole diff. Look for new permissions, secrets that could leak, untrusted text in a shell command, the wrong runner, a break in where a release comes from, and new architectures.
8. Merge, then update the callers to the new commit SHA.

If a change breaks an input or output, write down how to move over and update the callers together. Prefer a new input with a safe default over quietly changing what an existing one does.
