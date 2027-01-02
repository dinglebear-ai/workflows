# Changelog

## [1.2.0](https://github.com/dinglebear-ai/workflows/compare/v1.1.0...v1.2.0) (2027-01-02)


### Features

* let callers choose the runner of the Python security check ([#64](https://github.com/dinglebear-ai/workflows/issues/64)) ([84f5bf2](https://github.com/dinglebear-ai/workflows/commit/84f5bf2c80702c427df6a66e5d42cab46c30ba81))
* let callers choose the runner, and add a TOML check and a secret scan ([#63](https://github.com/dinglebear-ai/workflows/issues/63)) ([6671208](https://github.com/dinglebear-ai/workflows/commit/6671208769f8bfeccb76f17b8adf23ce21a92e54))

## 1.1.0 (2027-01-01)

### Added

- Reusable Apple Silicon CLI packaging, Claude and Codex plugin checks, and Rust coverage floors.
- MCP Registry publication with DNS verification and npm package visibility checks.
- Explicit arm64 contracts and runner pool acceptance jobs.

### Fixed

- Use the correct Python wheel architectures and wait for npm propagation.
- Detect required checks that could be silently skipped. Recognize the Rust 1.99 rustdoc lint name.


### Changed

- Align Rust builds on 1.99.1 and Kache 2.6.1. Keep remote cache writes on trusted builds.

- Relicense Dinglebear-owned original work under AGPL-3.0-only and document separate commercial licensing; third-party material retains its original terms.

### Documentation

* document the MinIO-only Kache remote, isolated local L1 stores, and retired
  NFS architecture

## 1.0.0 (2026-08-01)


### Features

* complete workflow and bootstrap source of truth ([#11](https://github.com/dinglebear-ai/workflows/issues/11)) ([695d2e5](https://github.com/dinglebear-ai/workflows/commit/695d2e56c5058d3f877e3c3752c68e5eabc1426a))
* enforce fleet repository contracts ([#13](https://github.com/dinglebear-ai/workflows/issues/13)) ([4db9c3e](https://github.com/dinglebear-ai/workflows/commit/4db9c3ef4161ed24141393f6c9ee086e8c398642))
* establish canonical workflow library ([25be025](https://github.com/dinglebear-ai/workflows/commit/25be025b6dacc7aa89e64187e8380b6d9ece4210))
* support lockfile-free Node launchers ([#19](https://github.com/dinglebear-ai/workflows/issues/19)) ([d7bbe71](https://github.com/dinglebear-ai/workflows/commit/d7bbe71ddc1157e32ed0bebf928fc07438ba58b0))


### Bug Fixes

* align actionlint and shellcheck validation ([7fd37c0](https://github.com/dinglebear-ai/workflows/commit/7fd37c064b07fe1d980e39cb34c9878d840791ae))
* make hosted validation self-contained ([afe0de8](https://github.com/dinglebear-ai/workflows/commit/afe0de88b4d49aa21f9a45935e4fea1894359f39))
* make shared workflow setup cache-safe ([#22](https://github.com/dinglebear-ai/workflows/issues/22)) ([98e4081](https://github.com/dinglebear-ai/workflows/commit/98e40816bfab64ed9fcce82236e9ecb0c0055d7d))
* prepare marketplace validation tools ([#23](https://github.com/dinglebear-ai/workflows/issues/23)) ([542ea7b](https://github.com/dinglebear-ai/workflows/commit/542ea7b7e5ca2d4e21f3277bfcf158584fee90ec))
* preserve historical documentation trees ([#16](https://github.com/dinglebear-ai/workflows/issues/16)) ([be87fa3](https://github.com/dinglebear-ai/workflows/commit/be87fa31003a24df3759044082a7762628dd9cfc))
* route jobs through scale-set pool selectors ([#26](https://github.com/dinglebear-ai/workflows/issues/26)) ([d1a41a7](https://github.com/dinglebear-ai/workflows/commit/d1a41a7af9c41189e0f1062234364f5814bda99d))
* safely expand shell validation globs ([4307d0b](https://github.com/dinglebear-ai/workflows/commit/4307d0b687616959191865ab7fc63ca4c7a304bb))
* scope fleet contract to maintained sources ([#15](https://github.com/dinglebear-ai/workflows/issues/15)) ([8ef2adc](https://github.com/dinglebear-ai/workflows/commit/8ef2adccecdc7e3add160d4e314d1e4b578cf2da))
* support cross-repository workflow contracts ([#21](https://github.com/dinglebear-ai/workflows/issues/21)) ([eb5f36c](https://github.com/dinglebear-ai/workflows/commit/eb5f36cf517ffc949aca1c81e2ccbc71b5a85267))
* support explicit frozen Cargo fixtures ([#18](https://github.com/dinglebear-ai/workflows/issues/18)) ([2650efa](https://github.com/dinglebear-ai/workflows/commit/2650efa9e06ec76992d82022f15b7bfd276166a2))
* support explicit unsafe FFI lint boundaries ([#17](https://github.com/dinglebear-ai/workflows/issues/17)) ([0a7e39a](https://github.com/dinglebear-ai/workflows/commit/0a7e39aa6cde10bc3dc21de67b97b13e54a7fc6a))
* update cargo-deny for CVSS 4.0 advisories ([#25](https://github.com/dinglebear-ai/workflows/issues/25)) ([66e64b9](https://github.com/dinglebear-ai/workflows/commit/66e64b9f31de7ac1f9aa8c9f87ede9bbec5eae1d))


### Performance Improvements

* batch fleet contract repository scans ([#14](https://github.com/dinglebear-ai/workflows/issues/14)) ([328afd4](https://github.com/dinglebear-ai/workflows/commit/328afd4a60a05a485c793e5d7eed75e239c7456a))

## Changelog

All notable changes are managed by Release Please from Conventional Commits.
