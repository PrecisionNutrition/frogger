# Homebrew + PyPI Release Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make frogger installable via `brew install precisionnutrition/tap/frogger` (and `uv tool install frogger-cli`), with releases fully automated by pushing a version tag.

**Architecture:** The frogger repo publishes `frogger-cli` to PyPI via GitHub Actions trusted publishing on `v*` tags, then fires a `repository_dispatch` to a new `PrecisionNutrition/homebrew-tap` repo, whose bump workflow rewrites the formula (URL, sha256, resource pins), tests it, and merges it via PR.

**Tech Stack:** hatchling, uv, GitHub Actions, PyPI trusted publishing (OIDC), Homebrew Python virtualenv formula.

**Spec:** `docs/superpowers/specs/2026-08-19-homebrew-release-design.md`

## Global Constraints

- PyPI distribution name is exactly `frogger-cli`; console script stays `frogger`; formula name stays `frogger`.
- License is MIT.
- Requires Python `>=3.12`; formula depends on `python@3.13`.
- Release workflows must never store PyPI API tokens (trusted publishing only).
- Release tests exclude the `integration` marker (they hit the live GlassFrog API).
- Prose files (README, RELEASING) must not use unpaired em-dashes (PN voice rule; a hook enforces this).
- The tap repo is authored locally at `/Users/alaina/projects/homebrew-tap` (pushed to GitHub in the final wiring task).

---

### Task 1: MIT license and PyPI-ready package metadata

**Files:**
- Create: `LICENSE`
- Modify: `pyproject.toml`

**Interfaces:**
- Produces: distribution name `frogger-cli` (used by Task 2's version lookup, Task 4's publish, Task 6's formula and scripts).

- [ ] **Step 1: Write `LICENSE`** with the standard MIT text, copyright line: `Copyright (c) 2026 Precision Nutrition, Inc.`

- [ ] **Step 2: Update `pyproject.toml`.** Replace the `[build-system]` and `[project]` sections (leave `[project.optional-dependencies]`, `[project.scripts]`, hatch, and pytest sections as they are):

```toml
[build-system]
requires = ["hatchling>=1.26"]
build-backend = "hatchling.build"

[project]
name = "frogger-cli"
version = "0.1.0"
description = "GlassFrog API v3 CLI, SDK, and MCP server"
readme = "README.md"
license = "MIT"
license-files = ["LICENSE"]
authors = [{ name = "Precision Nutrition" }]
requires-python = ">=3.12"
classifiers = [
    "Development Status :: 4 - Beta",
    "Environment :: Console",
    "Intended Audience :: Developers",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Topic :: Office/Business",
]
dependencies = [
    "httpx>=0.27",
    "pydantic>=2.0",
    "click>=8.0",
    "fastmcp>=2.0",
]

[project.urls]
Homepage = "https://github.com/PrecisionNutrition/frogger"
Repository = "https://github.com/PrecisionNutrition/frogger"
Issues = "https://github.com/PrecisionNutrition/frogger/issues"
```

- [ ] **Step 3: Verify the package builds under the new name**

Run: `uv build`
Expected: creates `dist/frogger_cli-0.1.0.tar.gz` and `dist/frogger_cli-0.1.0-py3-none-any.whl` with no errors.

- [ ] **Step 4: Verify tests still pass**

Run: `uv run pytest -m "not integration" -q`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add LICENSE pyproject.toml
git commit -m "feat: rename distribution to frogger-cli and add MIT license + PyPI metadata"
```

---

### Task 2: `frogger --version` flag (TDD)

The Homebrew formula's `test do` block asserts on `--version` output; the CLI does not have that flag yet.

**Files:**
- Modify: `src/frogger_cli/main.py` (top of file and the `@click.group()` decorator block)
- Test: `tests/unit/test_cli_version.py`

**Interfaces:**
- Consumes: distribution name `frogger-cli` from Task 1.
- Produces: `frogger --version` printing `frogger, version <X.Y.Z>` (asserted by the formula in Task 6).

- [ ] **Step 1: Write the failing test** in `tests/unit/test_cli_version.py`:

```python
"""Tests for the --version flag."""

import re

from click.testing import CliRunner

from frogger_cli.main import cli


def test_version_flag_prints_version_and_exits_zero():
    result = CliRunner().invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert re.match(r"^frogger, version \d+\.\d+\.\d+", result.output)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/unit/test_cli_version.py -v`
Expected: FAIL (exit code 2, "No such option: --version").

- [ ] **Step 3: Implement.** In `src/frogger_cli/main.py`, add after the existing imports:

```python
from importlib import metadata

try:
    __version__ = metadata.version("frogger-cli")
except metadata.PackageNotFoundError:  # running from a source tree without install
    __version__ = "0.0.0+dev"
```

and add one decorator line to the `cli` group, directly under `@click.group()`:

```python
@click.group()
@click.version_option(version=__version__, prog_name="frogger")
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/unit/ -q`
Expected: all pass, including the new test.

- [ ] **Step 5: Commit**

```bash
git add tests/unit/test_cli_version.py src/frogger_cli/main.py
git commit -m "feat: add frogger --version flag"
```

---

### Task 3: CI workflow

**Files:**
- Create: `.github/workflows/ci.yml`

**Interfaces:**
- Produces: the canonical test invocation reused by Task 4's release workflow.

- [ ] **Step 1: Write `.github/workflows/ci.yml`:**

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - run: uv sync --extra dev
      - run: uv run pytest -m "not integration"
```

- [ ] **Step 2: Validate the YAML parses**

Run: `uv run --no-project python -c "import yaml,sys; yaml.safe_load(open('.github/workflows/ci.yml'))" 2>/dev/null || python3 -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yml'))"`
Expected: no output, exit 0. (If PyYAML is unavailable, `ruby -ryaml -e "YAML.load_file('.github/workflows/ci.yml')"` works on macOS.)

- [ ] **Step 3: Commit**

```bash
git add .github/workflows/ci.yml
git commit -m "ci: run non-integration tests on push and PR"
```

---

### Task 4: Release workflow (tag → PyPI → tap dispatch)

**Files:**
- Create: `.github/workflows/release.yml`

**Interfaces:**
- Consumes: distribution `frogger-cli` (Task 1).
- Produces: PyPI release of `frogger-cli==<tag>`; `repository_dispatch` event `frogger-release` with `client_payload.version` (consumed by the tap's bump workflow, Task 6). Requires repo secret `TAP_DISPATCH_TOKEN` and GitHub environment `pypi` (created in Task 7).

- [ ] **Step 1: Write `.github/workflows/release.yml`:**

```yaml
name: Release

on:
  push:
    tags: ["v*"]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - name: Verify tag matches pyproject version
        run: |
          TAG="${GITHUB_REF_NAME#v}"
          VERSION="$(python3 -c 'import tomllib; print(tomllib.load(open("pyproject.toml","rb"))["project"]["version"])')"
          if [ "$TAG" != "$VERSION" ]; then
            echo "Tag v$TAG does not match pyproject.toml version $VERSION" >&2
            exit 1
          fi
      - run: uv sync --extra dev
      - run: uv run pytest -m "not integration"

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - run: uv build
      - uses: actions/upload-artifact@v4
        with:
          name: dist
          path: dist/

  publish:
    needs: build
    runs-on: ubuntu-latest
    environment: pypi
    permissions:
      id-token: write
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: dist
          path: dist/
      - uses: pypa/gh-action-pypi-publish@release/v1

  notify-tap:
    needs: publish
    runs-on: ubuntu-latest
    steps:
      - name: Dispatch bump to homebrew-tap
        env:
          GH_TOKEN: ${{ secrets.TAP_DISPATCH_TOKEN }}
        run: |
          gh api repos/PrecisionNutrition/homebrew-tap/dispatches \
            -f event_type=frogger-release \
            -f "client_payload[version]=${GITHUB_REF_NAME#v}"
```

- [ ] **Step 2: Validate the YAML parses** (same command pattern as Task 3 Step 2, against `release.yml`). Expected: exit 0.

- [ ] **Step 3: Commit**

```bash
git add .github/workflows/release.yml
git commit -m "ci: publish to PyPI and dispatch tap bump on version tags"
```

---

### Task 5: README install docs and RELEASING guide

**Files:**
- Modify: `README.md` (the `## Install` section, lines 7-14)
- Create: `RELEASING.md`

- [ ] **Step 1: Replace the `## Install` section of `README.md`** (keep everything from `## API Key Setup` down unchanged) with:

```markdown
## Install

### Homebrew (recommended)

​```bash
brew install precisionnutrition/tap/frogger
​```

### uv or pipx

​```bash
uv tool install frogger-cli
# or
pipx install frogger-cli
​```

Both install the `frogger` command. The MCP server ships in the same package.

## Development install

​```bash
git clone git@github.com:PrecisionNutrition/frogger.git
cd frogger
uv sync --extra dev
​```
```

(The inner code fences above are marked with zero-width characters so this plan renders; strip them when writing the real README. Leave the `## MCP Server` section's `python -m glassfrog_mcp` commands unchanged, since they apply to source installs, but add this one line at the top of that section: "Installed via Homebrew or pipx? Run the MCP server without a checkout: `uvx --from frogger-cli python -m glassfrog_mcp`.")

- [ ] **Step 2: Write `RELEASING.md`:**

```markdown
# Releasing frogger

## Steps

1. Bump `version` in `pyproject.toml` and commit to `main`.
2. Tag and push:

   ​```bash
   git tag v<X.Y.Z>
   git push origin main v<X.Y.Z>
   ​```

3. The `Release` workflow runs tests, builds, publishes `frogger-cli` to PyPI
   via trusted publishing, then dispatches a bump to
   `PrecisionNutrition/homebrew-tap`, whose workflow updates and tests the
   formula and merges the bump PR.

The tag must match the `pyproject.toml` version; the workflow fails otherwise.

## Manual recovery

If the tap bump fails or is missed, run the tap repo's `Bump frogger` workflow
manually (workflow_dispatch) with the version number.

## One-time setup (already done, for reference)

- PyPI trusted publisher for `frogger-cli`: repo `PrecisionNutrition/frogger`,
  workflow `release.yml`, environment `pypi`.
- GitHub environment `pypi` in this repo.
- Secret `TAP_DISPATCH_TOKEN`: fine-grained PAT with contents + pull-request
  write on `PrecisionNutrition/homebrew-tap`.
```

- [ ] **Step 3: Commit**

```bash
git add README.md RELEASING.md
git commit -m "docs: Homebrew/uv install instructions and release guide"
```

---

### Task 6: Homebrew tap repo content

Author the tap locally at `/Users/alaina/projects/homebrew-tap` (new git repo; pushed in Task 7).

**Files:**
- Create: `/Users/alaina/projects/homebrew-tap/Formula/frogger.rb`
- Create: `/Users/alaina/projects/homebrew-tap/scripts/update_formula.py`
- Create: `/Users/alaina/projects/homebrew-tap/.github/workflows/bump.yml`
- Create: `/Users/alaina/projects/homebrew-tap/.github/workflows/tests.yml`
- Create: `/Users/alaina/projects/homebrew-tap/README.md`

**Interfaces:**
- Consumes: `repository_dispatch` event `frogger-release` with `client_payload.version` (Task 4); PyPI sdist of `frogger-cli` (Task 4); `frogger --version` output (Task 2).

- [ ] **Step 1: Init the repo**

```bash
mkdir -p /Users/alaina/projects/homebrew-tap/Formula /Users/alaina/projects/homebrew-tap/scripts /Users/alaina/projects/homebrew-tap/.github/workflows
cd /Users/alaina/projects/homebrew-tap && git init -b main
```

- [ ] **Step 2: Write `Formula/frogger.rb`** (placeholder url/sha256 are rewritten by `scripts/update_formula.py` before Homebrew ever evaluates them; resources are filled by `brew update-python-resources` on the first bump run):

```ruby
class Frogger < Formula
  include Language::Python::Virtualenv

  desc "GlassFrog API v3 CLI, SDK, and MCP server"
  homepage "https://github.com/PrecisionNutrition/frogger"
  url "PLACEHOLDER_URL"
  sha256 "PLACEHOLDER_SHA256"
  license "MIT"

  depends_on "python@3.13"
  depends_on "rust" => :build # pydantic-core builds from source

  def install
    virtualenv_install_with_resources
  end

  test do
    assert_match "GlassFrog", shell_output("#{bin}/frogger --help")
    assert_match version.to_s, shell_output("#{bin}/frogger --version")
  end
end
```

- [ ] **Step 3: Write `scripts/update_formula.py`:**

```python
#!/usr/bin/env python3
"""Point Formula/frogger.rb at a given frogger-cli release on PyPI.

Usage: update_formula.py <version>

Retries while PyPI propagates the new release, then rewrites the formula's
url and sha256 lines in place.
"""

import json
import re
import sys
import time
import urllib.error
import urllib.request

FORMULA = "Formula/frogger.rb"
ATTEMPTS = 10
DELAY_SECONDS = 30


def fetch_release(version: str) -> dict:
    url = f"https://pypi.org/pypi/frogger-cli/{version}/json"
    for attempt in range(1, ATTEMPTS + 1):
        try:
            with urllib.request.urlopen(url) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            if exc.code != 404 or attempt == ATTEMPTS:
                raise
            print(f"PyPI 404 for {version} (attempt {attempt}/{ATTEMPTS}); retrying...")
            time.sleep(DELAY_SECONDS)
    raise RuntimeError("unreachable")


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1].strip():
        print("usage: update_formula.py <version>", file=sys.stderr)
        return 2
    version = sys.argv[1].strip().lstrip("v")
    if not re.fullmatch(r"[0-9]+(\.[0-9]+)*([a-z0-9.]*)", version):
        print(f"invalid version: {version!r}", file=sys.stderr)
        return 2

    data = fetch_release(version)
    sdists = [f for f in data["urls"] if f["packagetype"] == "sdist"]
    if not sdists:
        print(f"no sdist on PyPI for frogger-cli {version}", file=sys.stderr)
        return 1
    sdist = sdists[0]

    with open(FORMULA, encoding="utf-8") as fh:
        text = fh.read()
    new_text = re.sub(r'^  url ".*"$', f'  url "{sdist["url"]}"', text, count=1, flags=re.M)
    new_text = re.sub(
        r'^  sha256 ".*"$',
        f'  sha256 "{sdist["digests"]["sha256"]}"',
        new_text,
        count=1,
        flags=re.M,
    )
    with open(FORMULA, "w", encoding="utf-8") as fh:
        fh.write(new_text)
    print(f"Formula updated to frogger-cli {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

- [ ] **Step 4: Smoke-test the script's rewrite logic locally** (uses the existing PyPI `frogger` project? No: there is no `frogger-cli` release yet, so test only the failure path and arg validation):

Run: `cd /Users/alaina/projects/homebrew-tap && python3 scripts/update_formula.py; echo "exit=$?"`
Expected: usage message, `exit=2`.

Run: `python3 -c "import ast; ast.parse(open('scripts/update_formula.py').read())" && ruby -c Formula/frogger.rb`
Expected: `Syntax OK` for the formula, no Python syntax errors.

- [ ] **Step 5: Write `.github/workflows/bump.yml`:**

```yaml
name: Bump frogger

on:
  repository_dispatch:
    types: [frogger-release]
  workflow_dispatch:
    inputs:
      version:
        description: "frogger-cli version, e.g. 0.2.0"
        required: true

permissions:
  contents: write
  pull-requests: write

jobs:
  bump:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4
      - name: Determine version
        id: ver
        run: |
          VERSION="${{ github.event.inputs.version || github.event.client_payload.version }}"
          echo "version=${VERSION#v}" >> "$GITHUB_OUTPUT"
      - name: Update formula url and sha256
        run: python3 scripts/update_formula.py "${{ steps.ver.outputs.version }}"
      - name: Register checkout as the tap
        run: |
          mkdir -p "$(brew --repository)/Library/Taps/precisionnutrition"
          ln -s "$GITHUB_WORKSPACE" "$(brew --repository)/Library/Taps/precisionnutrition/homebrew-tap"
      - name: Regenerate Python resources
        run: brew update-python-resources precisionnutrition/tap/frogger
      - name: Build and test formula
        run: |
          brew install --build-from-source precisionnutrition/tap/frogger
          brew test precisionnutrition/tap/frogger
      - name: Open bump PR
        id: pr
        uses: peter-evans/create-pull-request@v6
        with:
          branch: bump-frogger-${{ steps.ver.outputs.version }}
          title: "frogger ${{ steps.ver.outputs.version }}"
          commit-message: "frogger ${{ steps.ver.outputs.version }}"
          body: "Automated bump. Formula was built from source and `brew test`ed in the bump workflow before this PR was opened."
      - name: Enable auto-merge
        if: steps.pr.outputs.pull-request-number
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: gh pr merge --auto --squash "${{ steps.pr.outputs.pull-request-number }}" --repo "$GITHUB_REPOSITORY"
```

Note for the implementer: PRs opened with the default `GITHUB_TOKEN` do not trigger other workflows, so `tests.yml` will not run on these bump PRs. That is acceptable: the bump job itself already built and tested the formula. With no required checks configured, `gh pr merge --auto` merges immediately.

- [ ] **Step 6: Write `.github/workflows/tests.yml`** (covers human-made formula PRs):

```yaml
name: Test formula

on:
  pull_request:
    paths: ["Formula/**"]

jobs:
  test:
    runs-on: macos-latest
    steps:
      - uses: actions/checkout@v4
      - name: Register checkout as the tap
        run: |
          mkdir -p "$(brew --repository)/Library/Taps/precisionnutrition"
          ln -s "$GITHUB_WORKSPACE" "$(brew --repository)/Library/Taps/precisionnutrition/homebrew-tap"
      - name: Build and test formula
        run: |
          brew install --build-from-source precisionnutrition/tap/frogger
          brew test precisionnutrition/tap/frogger
```

- [ ] **Step 7: Write `README.md`:**

```markdown
# PrecisionNutrition Homebrew Tap

​```bash
brew install precisionnutrition/tap/frogger
​```

Formulas here are bumped automatically when a release is tagged in the source
repo. `frogger` comes from
[PrecisionNutrition/frogger](https://github.com/PrecisionNutrition/frogger).
```

- [ ] **Step 8: Validate both workflow YAMLs parse** (same YAML check as Task 3 Step 2). Expected: exit 0 for both files.

- [ ] **Step 9: Commit**

```bash
cd /Users/alaina/projects/homebrew-tap
git add -A
git commit -m "feat: add frogger formula with automated bump workflow"
```

---

### Task 7: Wiring, first release, end-to-end verification

Partly manual: repo creation, PyPI trusted publisher, and the PAT need Alaina's accounts.

- [ ] **Step 1: Push frogger changes**

```bash
cd /Users/alaina/projects/frogger && git push origin main
```

Expected: CI workflow runs on GitHub and passes (`gh run watch` or `gh run list --limit 1`).

- [ ] **Step 2 (Alaina or agent with org perms): Create and push the tap repo**

```bash
cd /Users/alaina/projects/homebrew-tap
gh repo create PrecisionNutrition/homebrew-tap --public --source . --push \
  --description "Homebrew formulas for PrecisionNutrition tools"
```

- [ ] **Step 3 (Alaina, browser): PyPI trusted publisher.** On pypi.org: Account → Publishing → "Add a new pending publisher": project `frogger-cli`, owner `PrecisionNutrition`, repo `frogger`, workflow `release.yml`, environment `pypi`.

- [ ] **Step 4 (Alaina, browser): GitHub setup.** In `PrecisionNutrition/frogger` settings: create environment `pypi`; add secret `TAP_DISPATCH_TOKEN` (fine-grained PAT scoped to `PrecisionNutrition/homebrew-tap` with Contents: read/write and Pull requests: read/write). In `homebrew-tap` settings: enable "Allow auto-merge".

- [ ] **Step 5: Cut v0.2.0**

```bash
cd /Users/alaina/projects/frogger
# bump version in pyproject.toml from 0.1.0 to 0.2.0, then:
git add pyproject.toml && git commit -m "chore: bump version to 0.2.0" && git push
git tag v0.2.0 && git push origin v0.2.0
gh run watch
```

Expected: Release workflow green; `frogger-cli 0.2.0` visible at https://pypi.org/project/frogger-cli/; bump PR opened and merged in homebrew-tap.

- [ ] **Step 6: Verify the Homebrew install end-to-end**

```bash
brew install precisionnutrition/tap/frogger
frogger --version   # expect: frogger, version 0.2.0
frogger --help
```

- [ ] **Step 7: Verify uv path**

```bash
uv tool install frogger-cli && frogger --version
```
