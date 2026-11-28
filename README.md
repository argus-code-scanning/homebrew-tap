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

To update for a new release:

```bash
brew bump-formula-pr --url <sdist url> --sha256 <sha256> argus-code-scanning/tap/argus-scan
brew update-python-resources argus-code-scanning/tap/argus-scan
brew install --build-from-source argus-code-scanning/tap/argus-scan
brew test argus-code-scanning/tap/argus-scan
brew audit --strict --online argus-code-scanning/tap/argus-scan
```

`update-python-resources` only resolves packages uploaded more than a day ago, so run it the day after a PyPI release. `tree-sitter-typescript` comes from its GitHub release because the 0.23.2 sdist on PyPI is missing `tree_sitter/parser.h`.
