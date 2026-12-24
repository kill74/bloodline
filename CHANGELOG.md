# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Project scaffold: pinned Blood toolchain `0.0.22`, CI gate
  (`blood check` / `blood lint` / `blood test`), and repository hygiene.
- Dependencies: Blood `git` and `tui` packages (locked in `package.lock`).
- Spike verifying `pkg/git` walk/diff/blob APIs end-to-end; findings in
  `docs/spike-pkg-git.md`.

[Unreleased]: https://github.com/kill74/bloodline/compare/v0.1.0...HEAD
