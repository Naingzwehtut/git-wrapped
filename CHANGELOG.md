# Changelog

All notable changes to git-wrapped. Versions follow [Semantic Versioning](https://semver.org).

## Unreleased

### Fixed
- Python writes `\n` line endings on Windows, so its output matches Go and JS byte for byte.
- JavaScript sorts names and paths by code point, matching Python and Go for emoji and other non-BMP characters.
- Python accepts only ASCII digits in `--year` (it used to accept full-width digits like `２０２６`).
- Golden test files keep LF line endings on Windows checkouts.
- Python's `--year` and numstat parsing ignore non-ASCII digits, like Go and JS.

### Added
- New languages: `.mts`/`.cts` (TypeScript), `.pyi` (Python), Groovy, F#, Astro and HCL.
- Unit tests for Go, Python and JavaScript, with render-helper cases shared by all three.
- Checks that the language tables and version strings agree across implementations.
- `tests/run.sh` options `PYTHON=` and `IMPLS=` for machines without every toolchain.
- README sections on exit codes and `--json` scripting.
- CI runs on Windows as well as Linux and macOS, and checks `gofmt`.
- Tests that `--help`/`--version` match everywhere and that the SVG card is valid, escaped XML.

## 0.1.0

First release: Go, Python and JavaScript versions with identical terminal output, JSON and SVG share card.
