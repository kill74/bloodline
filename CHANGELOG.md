# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Player UI at narrow and short terminals: the breakdown panel is hidden
  below 64 columns (and uses a compact 28-cell card at 64–73) so block
  headers no longer collide with totals and keys no longer crush; the chart
  takes the full width instead. The hidden metrics strip no longer leaves
  blank rows, the churn chart no longer clips its date footer at short
  heights, the header truncates its title instead of dropping the playback
  state, the metrics strip omits a zero churn side, the footer picks hints
  and right text that fit, axis minus signs match the readout, and
  terminals below 44×12 show a short message instead of clipped panels.
- Churn pulse: falling deletion bars and dim future bars fill partial cells
  from the top, so they connect to the row above instead of showing detached
  blocks. Re-recorded `docs/assets/demo.gif`.

### Changed

- Player UI: the default chart is now a commit-churn pulse — additions rise
  above the zero line in an emerald gradient, deletions drop below it in
  rose, the current frame is pale ice, and future commits are a faint ghost
  skyline — replacing the cumulative area chart as the default view. `m`
  cycles the chart between churn, LOC, and files; the cumulative views keep
  sub-cell partial blocks, full-width short histories, and a live
  `now`/`peak` readout (the pulse header shows the add/delete peaks).
  Breakdown bars are color-coded per block (directory, extension, author),
  the header shows the playback speed, and the footer hints adapt to the
  terminal width (with the commit span on wide terminals) instead of
  repeating the frame counter. `+`/`-` change playback speed (0.5x, 1x, 2x,
  4x).

## [0.2.1] - 2026-12-25

### Changed

- Player UI redesigned as a dashboard (btop/lazygit conventions): raised
  header bar with play-state, commit meta line (short oid, date, author,
  summary), and a metric strip with semantic green/red churn. The chart now
  draws the full history at a fixed scale — a height-gradient filled area
  behind the playhead, a faint ghost contour of the future ahead, sparse
  fixed-width axis labels, a ▼ playhead marker, and a progress bar.
  Breakdown entries became full-width stacked bars (key + `loc · %` over an
  eighths-fractional bar scaled to the block max) spread over the panel
  height, with block totals in the section headers. New keys: arrow keys,
  `j`/`k`, `g`/`G` (and Home/End) for first/last commit.
- Re-recorded `docs/assets/demo.gif`.

### Fixed

- `tools/render-demo-frames.py` applied each SGR sequence before drawing the
  preceding text chunk, shifting every recorded span's color by one; it now
  applies sequences after their chunk and handles SGR 39/49 defaults.
  `tools/record-demo-gif.sh` sets truecolor env vars inline for the pane.

## [0.2.0] - 2026-12-24

### Added

- Project scaffold: pinned Blood toolchain `0.0.22`, CI gate
  (`blood check` / `blood lint` / `blood test`), and repository hygiene.
- Dependencies: Blood `git` and `tui` packages (locked in `package.lock`).
- Spike verifying `pkg/git` walk/diff/blob APIs end-to-end; findings in
  `docs/spike-pkg-git.md`.
- Pure timeline core (`bloodline.timeline`): incremental LOC/file tracking
  with per-directory, per-extension, and per-author breakdowns, churn,
  stride sampling, and invariant tests over generated histories.
- Git source layer (`bloodline.gitsource`): translates a repository into
  core inputs via `pkg/git` — first-parent walks, ranges (`A..B`), and
  `max_count` windows with baseline seeding so totals stay exact.
  Integration-tested against a fixture repository built in a temp dir.
- Headless CLI (`@derive(cli.Command)`): `--stats`, `--export FILE|-`,
  `--snapshot REV`, `--rev`, `-n/--max-commits`, `--stride`, `--all-parents`,
  framework `--help`/`--version`, and friendly mapped git errors with exit
  codes (1 = repository/revision, 2 = usage).
- Terminal player (`bloodline.player`, default mode): autoplaying LOC area
  chart, scrubber, current-frame breakdowns, and controls (buttons,
  space/n/p/q keys) driven by a forked ticker task over a wake channel.
  Headless-tested with `tui.TestApp` and pty-smoke-tested end-to-end.
- `--demo`: replay a bundled, deterministic 60-commit sample history
  (composes with `--stats`/`--export`/`--snapshot`).
- Piped stdout in player mode falls back to the compact stats summary
  instead of a terminal UI that cannot run.
- README hero GIF of the player (recorded from the real TUI via tmux,
  reproducible with `tools/record-demo-gif.sh`), plus release workflow
  building tagged Linux binaries with checksums.

### Changed

- Player visual redesign (`bloodline.player`): the two panels now use
  rounded theme borders that fill the terminal, the share bars gained a
  faint `░` track and a fixed-width key column (keys truncate with `…`
  instead of overflowing), the top share row is emphasized, the churn
  delta reads in a blue secondary, and the footer is a themed
  `tui.kit.key_hints` row. Re-recorded `docs/assets/demo.gif`.
- Performance: incremental aggregation in `bloodline.timeline` (breakdowns
  and totals maintained per change instead of rebuilt per frame) and
  parallel blob line-counting in `bloodline.gitsource`
  (`std.tasks.par_map_dynamic`). `--stats` on a 250-commit / 4.4M-LOC
  repository went from ~0.97s to ~0.33s (2.95x), with byte-identical output.

### Fixed

- `player.draw` no longer traps with `integer_overflow` on narrow terminals:
  the right-panel inner width (`right_w - 4`) and the left-panel remainder
  (`cols - right_w - 4`) are now floored at zero for `cols <= 9`, where the
  old unsigned subtractions wrapped the checked-trap arithmetic (regression
  test sweeps widths 1–25 and 1–2 row grids through `tui.TestApp`).
- `output.format_date` no longer traps for `timestamp == i64::MIN`: the
  pre-1970 floor-day division negated the timestamp, which overflows for the
  most negative `i64`; it now uses the non-overflowing identity
  `~timestamp / 86400 - 1`.
- `output.frame_text` no longer traps on oids shorter than 7 characters:
  the `oid[0..7]` prefix slice is replaced by a length-guarded slice that
  prints short oids whole.

[Unreleased]: https://github.com/kill74/bloodline/compare/v0.2.1...HEAD
[0.2.1]: https://github.com/kill74/bloodline/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/kill74/bloodline/compare/v0.1.0...v0.2.0
