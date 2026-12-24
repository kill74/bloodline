# bloodline

**Watch a codebase grow up.** `bloodline` replays a local Git repository's
history as a timelapse — files, lines of code, and directory/language share
evolving commit by commit — in a fast terminal player, with headless
`--stats` / `--export` modes for scripting.

Written in [Blood](https://github.com/anomalyco/blood) on top of its pure-Blood
read-only `pkg/git` library (zero shell-outs to `git` from the library itself).

> Status: pre-alpha, in active development. Blood itself is pre-alpha with no
> backward-compatibility guarantee before 1.0; this project pins the
> `0.0.22` toolchain (see `package.blood`).

## Install

Requires Linux x86-64 (glibc 2.27+), Clang 16+, and the Blood toolchain:

```sh
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh
sh install.sh --version 0.0.22
export PATH="$HOME/.blood/bin:$PATH"
```

Then build from source:

```sh
git clone https://github.com/kill74/bloodline.git
cd bloodline
blood build -o bloodline .   # or: blood run
```

Prebuilt Linux binaries are attached to
[GitHub releases](https://github.com/kill74/bloodline/releases) from v0.1.0.

## Usage

```sh
bloodline [PATH] [--rev A..B] [--stride N] [--first-parent]
bloodline --stats        # summary table, no UI
bloodline --export out.json
bloodline --demo          # replay a bundled sample timeline
```

`--help` lists every flag. `PATH` defaults to the current directory and must
be a local Git repository (clone it first — `bloodline` never touches the
network).

## Develop

```sh
blood test     # inner loop while editing
blood check    # finish gate
blood lint
```

See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/architecture.md](docs/architecture.md).

## License

MIT — see [LICENSE](LICENSE).
