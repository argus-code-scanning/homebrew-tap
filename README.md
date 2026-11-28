# Homebrew tap for Argus

[Argus](https://github.com/argus-code-scanning/argus-codescan-mcp) is a free, open-source security scanner: code (SAST), dependencies (SCA), secrets, IaC (Terraform, Ansible, Kubernetes, Docker), a launch check for apps built with AI tools, and an MCP server for AI clients.

## Install

```bash
brew install argus-code-scanning/tap/argus-scan
```

Or tap once, then use the short name:

```bash
brew tap argus-code-scanning/tap
brew install argus-scan
```

Works on macOS (Apple Silicon and Intel) and Linux. Homebrew installs Python and the libraries Argus needs; nothing else to set up.

## Use

```bash
argus scan all .                  # everything that applies to the project
argus scan vibe .                 # launch check for apps built with AI tools
argus unit-test .                 # is the app tested?
argus scan all . --fail-on high   # exit 1 on high or critical findings (CI)
argus mcp                         # MCP server for Cursor, Claude, VS Code…
```

Optional scanners (Semgrep, Trivy, Gitleaks, Checkov…) are used when installed; `argus tools` lists them with install hints.

## Update

```bash
brew update && brew upgrade argus-scan
```

## Other ways to install

`pip install argus-scan`, `npx argus-codescan` (Node, no Python), Docker (`ghcr.io/argus-code-scanning/argus-codescan-mcp`) and the VS Code extension: see the [main README](https://github.com/argus-code-scanning/argus-codescan-mcp#install).

## Maintainers

The formula installs argus-scan from PyPI into its own virtualenv. Homebrew's own `pydantic`, `cryptography` and `rpds-py` are used, so no Rust toolchain is needed; the formula therefore uses `python@3.14`, the Python those are built for.

**New releases are picked up automatically.** The *Update argus-scan* workflow runs every day at 06:40 UTC. Once a new argus-scan on PyPI is more than 24 hours old (Homebrew won't resolve newer uploads), it updates the formula and its Python resources, builds from source, runs `brew test` and `brew audit --strict --online` on macOS, and commits to `main` only if all of that passes. To run it now, use *Actions → Update argus-scan → Run workflow* (optionally with a version).

By hand, the same steps are:

```bash
python3 .github/scripts/update_formula.py set-version 0.13.1
brew update-python-resources argus-code-scanning/tap/argus-scan
python3 .github/scripts/update_formula.py fix-resources
brew install --build-from-source argus-code-scanning/tap/argus-scan
brew test argus-code-scanning/tap/argus-scan
brew audit --strict --online argus-code-scanning/tap/argus-scan
```

`fix-resources` swaps PyPI sdists that can't be built from source for the project's GitHub release (`tree-sitter-typescript` 0.23.2 is missing `tree_sitter/parser.h`); it does nothing once a fixed sdist is on PyPI.
