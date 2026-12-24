# Contributing

Thanks for your interest! `bloodline` is a small, focused tool; contributions
that keep it fast, tested, and dependency-light are welcome.

## Prerequisites

- Linux x86-64, glibc 2.27+, Clang 16+
- Blood `0.0.22` (pinned in `package.blood`; `blood` fetches it automatically):

  ```sh
  curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh
  sh install.sh --version 0.0.22
  export PATH="$HOME/.blood/bin:$PATH"
  ```

## Workflow

1. Branch or commit in small, logical steps — one concern per commit.
2. Inner loop while editing: `blood test`
   (it checks the selected tests and everything they reach).
3. Finish gate before committing: `blood check && blood lint && blood test`
   must all pass. CI runs the same gate.
4. Use [Conventional Commits](https://www.conventionalcommits.org/):
   `feat:`, `fix:`, `test:`, `docs:`, `chore:`, `refactor:`.
5. Update `CHANGELOG.md` under **Unreleased** for user-visible changes.

## Style

- Follow the Blood skill conventions (`blood guide`, `blood guide naming`):
  `pub` exports, `.len()` calls, `provide`-based services, no trailing `;`.
- Keep the parsing/aggregation core pure and property-tested; keep I/O
  (filesystem, terminal) at the edges behind services.
- Read-only by design: `bloodline` never writes to the target repository.

## Regenerating the demo GIF

`docs/assets/demo.gif` is recorded from the real TUI:

```sh
bash tools/record-demo-gif.sh   # captures tmux panes, then renders
```

The capture script records `bloodline --demo` into ANSI frames; the Python
script turns those frames into the GIF (needs `Pillow` and the JetBrains
Mono Nerd Font, whose cell width the chart depends on).

## Reporting bugs

Use the bug-report issue template. Include the `bloodline --version` output,
the exact command, and — for parsing failures — the repository shape
(packed/loose refs, SHA-1/SHA-256) without private code.
