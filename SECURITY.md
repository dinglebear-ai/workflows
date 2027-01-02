# Security policy

Found a security problem in these workflows? Tell us privately through GitHub Security Advisories for `dinglebear-ai/workflows`.

These matter most:

- a way for a fork or an untrusted pull request to read secrets
- event or input text that ends up in a shell command
- a release job or an untrusted job on our own runners
- an action or container that isn't pinned
- permissions that are higher than they should be
- publishing without checking which release it is
- publishing something other than what was tested
- a way around the x86_64-only rule

Please don't open a public issue with a working way to steal secrets or get around the publishing checks.
