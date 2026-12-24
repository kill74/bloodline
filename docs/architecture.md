# Architecture

`bloodline` is layered so the interesting logic is pure and testable, and
I/O lives at the edges behind Blood services.

## Layers

1. **Source** — reads a local repository via Blood's `pkg/git`
   (`needs { std.sys.Fs }`): commit walk (first-parent default), tree-to-tree
   diffs, blob contents. No network, no shelling out to `git`, never writes
   into the target repository.
2. **Core (pure)** — folds commits into a `Vec<Frame>` timeline. Each frame
   snapshots: totals (files, LOC, churn), plus breakdowns by directory,
   extension, and author. LOC is maintained incrementally: a
   `path -> lines` map is updated only for blobs the diff says changed.
   Aggregation invariants (totals = sum of parts, counts never negative,
   walk-order independence) are property-tested.
3. **Front-ends (thin)** — a TUI player (`pkg/tui`) for playback, and
   headless modes (`--stats`, `--export`, `--snapshot`) for scripting.
   Front-ends consume `Vec<Frame>`; they contain no aggregation logic.

## Data flow

```
repo ──pkg/git walk/diff──▶ CommitFacts ──pure fold──▶ Vec<Frame> ──▶ TUI / stats / export
```

Sampling: very large histories are bucketed (`--stride N` or weekly buckets)
after the spike measures real aggregation cost — see
[spike-pkg-git.md](spike-pkg-git.md).
