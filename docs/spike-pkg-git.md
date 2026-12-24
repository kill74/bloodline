# Spike: `pkg/git` (+ `pkg/tui`) API findings

Date: 2026-12-24 · Toolchain: Blood `0.0.22` · Method: throwaway `main`
walking a 3-commit fixture repo (add/modify/delete, fixed dates/authors),
then this repository itself. All signatures below were read with
`blood map --sig` / `blood show`, not guessed.

## Verdict

`pkg/git` covers everything the core needs, read-only, with no shell-outs:
repo discovery, commit walking, tree-to-tree diffs, and blob reads. The
spike produced correct per-commit diffs (kinds, paths, new-blob line counts)
on both the fixture and this repo. A non-repo path fails closed
(`git.Error.NotARepo`) — the real CLI must map that to a friendly message.

## APIs used (exact)

- `git.open(start) -> Repo` needs `Fs`, fails `{ git.Error, std.sys.IoError }`
  (discovers `.git` upward, falls back to bare at `start`).
- `git.object.Store.open(repo)`, `Store.read_blob(oid) -> Vec<u8>`,
  `git.rev.rev_parse(repo, mut store, "HEAD") -> git.Oid`.
- `git.rev.WalkOptions { order: .Topo, first_parent: true }` (partial literal;
  fields default), `Walk.new(opts)`, `walk.push(head)`,
  `walk.walk(mut store) -> Vec<git.rev.Entry>` — newest first; reverse for
  oldest→newest replay. `Entry.commit` has `tree`, `parents`, `author`
  (`name`, `email`, `timestamp: i64`, `tz_offset_min`), `message`, `summary`.
- `git.diff.diff_trees(mut store, prev_tree: Option<Oid>, .Some(tree),
  TreeDiffOptions.default()) -> Vec<FileDiff>`; `FileDiff` =
  `{ path, kind: .Added/.Deleted/.Modified/.TypeChanged, old_oid, new_oid }`.
  Incrementally diffing consecutive commits is correct (verified on
  add/modify/delete).

## Gotchas (compiler-enforced, learned the hard way)

- Locals are mutable until borrowed: `let mut` is rejected; write `let` and
  pass `mut store` explicitly at call sites.
- Method receivers with a `mut` parameter are automatic at dot-call sites:
  write `store.read_blob(oid)`, not `store.read_blob(mut store, oid)`
  (arity mismatch). Free functions still take `mut store` explicitly.
- `main` pattern: `pub fn main() -> u8 fails { … } { provide { std.sys.Host } { … } }`;
  the first user argument is `std.os.args()[0]` (not `[1]`).

## Decisions for the core

- **Line counting:** the spike counted lines via UTF-8 decode + `.lines()`;
  the core must instead scan blob bytes for `\n` so binary/generated files
  can't fail the whole run with `Malformed`. Undecodable blobs still get a
  byte-based line count (newlines are bytes).
- **LOC maintenance:** keep `path -> lines` map; recount only blobs the diff
  touches (`Added`/`Modified`/`TypeChanged` new side; drop on `Deleted`).
- **Stride:** measure aggregation cost on a large real history in the core
  step before finalising `--stride` semantics (every Nth commit vs weekly
  buckets). The spike's 2.4s on 3 commits is dominated by `blood run`
  compile+link, not the walk.

## `pkg/tui` (for the player step)

- Counter example in the fetched `pkg/tui/README.md` is the entry point:
  `tui.Runtime.new<Msg>(cols, rows, ui.tokens.Theme.Dark,
  terminal.caps_from_env(), config)`, `tui.run(mut rt, mut state, config,
  wake, inbox, draw, on_msg, on_key)` with trailing-brace closures;
  `tui.TestApp` draws headlessly for `blood test` (no terminal needed).
- Playback ticker: `fork` a task that sends `Msg` ticks into a
  `std.sync.Channel` and wakes via `terminal.WakeChannel` waker; `tui.run`
  runs inside a `scope`.
- Manifest will also need `ffi: Ffi {}` for the entry `main` (terminal C
  calls) — add it in the TUI step, not before.
- Native `pkg/ui` is **not** usable on this machine yet: Linux needs
  `wgpu-native` v29 in `/usr/local` (absent). TUI-first stands.
