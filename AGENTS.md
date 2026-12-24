# bloodline — agent notes

A Blood package that replays a local Git repository's history as a timelapse
(files, LOC, directory/language share over commits) with a TUI player and
headless `--stats` / `--export` modes.

## Commands

- `blood test` — inner loop while editing (checks selected tests + reach).
- `blood check` + `blood lint` — finish gate, run before every commit.
- `blood run` / `blood build -o bloodline .` — run / build the binary.
- `blood guide [topic]`, `blood guide std`, `blood map --sig …` — docs & signatures.
- Load the `blood` skill before writing `.blood` code.

## Conventions

- Toolchain pinned to `0.0.22` in `package.blood` (pre-alpha: no back-compat).
- Pure aggregation core; I/O (`pkg/git`, terminal, files) behind services
  (`needs { std.sys.Fs }`), replaceable in tests with `provide`.
- Conventional Commits; push only when check+lint+test are green.
- Read-only by design: never write into the target repository.

See `docs/architecture.md` for layering and `docs/spike-pkg-git.md` for the
`pkg/git` API findings the core is built on.
