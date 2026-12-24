# Security Policy

## Reporting a vulnerability

Please report privately via
[GitHub Security Advisories](https://github.com/kill74/bloodline/security/advisories/new)
instead of opening a public issue. Include reproduction steps and the
`bloodline --version` output. You'll get an acknowledgement within a few days.

## Scope & posture

- `bloodline` is **pre-alpha** software. Do not rely on it for security-critical
  decisions.
- It reads local Git repositories through Blood's `pkg/git`, which is
  read-only and fails closed on malformed or oversized input; `bloodline`
  itself never writes to the target repository and never uses the network.
- It does not handle credentials, secrets, or production data beyond the
  local repository you point it at. Exported timelines contain commit
  metadata (messages, authors, paths) from that repository — review before
  sharing an export publicly.
