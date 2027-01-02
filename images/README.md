# Images for CI jobs

These 3 images hold the tools that a GitHub Actions job needs, so the job doesn't have to install them. They are for Linux on x86_64.

| Image | What's inside |
|---|---|
| `ghcr.io/dinglebear-ai/workflows-ci-rust` | Rust 1.99.1, Clippy, rustfmt, cargo-nextest, cargo-deny, cargo-audit, kache, native build tools |
| `ghcr.io/dinglebear-ai/workflows-ci-python` | Python 3.14.6, uv 0.11.31, Ruff 0.16.0, ty 0.0.65, Pytest 9.1.1, pip-audit, build tools for native extensions |
| `ghcr.io/dinglebear-ai/workflows-ci-typescript` | Node 24.18.0, npm, pnpm 11.15.1, Bun 1.3.14 |

To use one, set `jobs.<job>.container.image` in your workflow. The image is only for the job. The runner still brings the runner program, the pool label, the work folder, Docker and the cache folders.

Every base image is pinned to one exact linux/amd64 version. The publish workflow builds only `linux/amd64`, and a quick test refuses anything else.

Your project's own packages are not in the images. They come from your repo's lock file, so you can update them without a new image.

## Build them yourself

```bash
./scripts/build-images.sh
./scripts/test-images.sh
```

To use another name for the local images:

```bash
IMAGE_PREFIX=registry.example.com/ci ./scripts/build-images.sh
```
