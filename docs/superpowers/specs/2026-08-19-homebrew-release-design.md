# Homebrew + PyPI Release Design

**Date:** 2026-08-19
**Status:** Approved

## Goal

Let users install frogger without cloning the repo:

- `brew install precisionnutrition/tap/frogger` (primary)
- `uv tool install frogger-cli` / `pipx install frogger-cli` (secondary, free by-product)

Releasing a new version must be a single action: push a `v*` git tag.

## Constraints and decisions

- The name `frogger` is taken on PyPI (as is `glassfrog`). The PyPI distribution is
  named **`frogger-cli`**. The installed console script remains `frogger`, and the
  Homebrew formula remains `frogger`.
- License: **MIT** (added to the repo and package metadata).
- The GitHub repo is public, so Homebrew needs no auth to fetch sources.
- PyPI publishing uses **trusted publishing** (OIDC): no long-lived API tokens.

## Components

### 1. Package metadata (`pyproject.toml`, this repo)

- `[project] name = "frogger-cli"`; version stays here as the single source of truth.
- Add: `readme`, `license` (MIT), `authors`, `classifiers`, `[project.urls]`
  (Homepage/Repository/Issues).
- Add a `LICENSE` file (MIT).
- Console script `frogger` and package layout (`src/glassfrog`, `src/frogger_cli`,
  `src/glassfrog_mcp`) are unchanged.
- README gets an Installation section (brew, uv tool, pipx) replacing the
  clone-based instructions; clone instructions move under a Development heading.

### 2. Release workflow (`.github/workflows/release.yml`, this repo)

Trigger: push of a tag matching `v*`.

1. **Test job:** install with `uv sync`, run `pytest -m "not integration"`.
2. **Guard:** verify the tag matches the version in `pyproject.toml`; fail fast on
   mismatch.
3. **Build job:** `uv build` producing sdist + wheel.
4. **Publish job:** `pypa/gh-action-pypi-publish` with OIDC trusted publishing,
   gated on the test job. Uses a GitHub `pypi` environment.
5. **Notify tap:** on successful publish, send `repository_dispatch`
   (event `frogger-release`, payload: version) to `PrecisionNutrition/homebrew-tap`
   using a fine-grained PAT/GitHub App token stored as secret `TAP_DISPATCH_TOKEN`.

A CI workflow (`ci.yml`) also runs the same non-integration tests on pushes/PRs to
`main`, so tags rarely fail at release time.

### 3. Homebrew tap (`PrecisionNutrition/homebrew-tap`, new repo)

- `Formula/frogger.rb`:
  - `depends_on "python@3.13"` (project requires >=3.12).
  - Source: `frogger-cli` sdist from PyPI (URL + sha256).
  - All transitive Python deps pinned as `resource` blocks;
    installed via `virtualenv_install_with_resources`.
  - `test do` runs `frogger --help` and asserts on output.
- README with install instructions.

### 4. Auto-bump workflow (in the tap repo)

Trigger: `repository_dispatch` event `frogger-release` (plus `workflow_dispatch`
with a version input for manual/backfill runs).

1. Wait/retry until the new sdist is visible on PyPI (publish is eventually
   consistent).
2. Update formula `url`/`sha256` from the PyPI JSON API.
3. Run `brew update-python-resources frogger` to regenerate resource pins.
4. `brew install --build-from-source` + `brew test` the formula.
5. Open a PR with the bump; enable auto-merge so it lands when checks pass.

## Error handling

- Tag/version mismatch fails the release before anything is published.
- PyPI publish failures stop the pipeline; the tap is never notified of a version
  that isn't on PyPI.
- The bump workflow's install+test step catches broken formulas before merge; a
  failed bump leaves an open PR with logs rather than a broken tap.
- `workflow_dispatch` on the bump workflow provides manual recovery for any
  missed/failed dispatch.

## Testing

- Unit/contract tests run in CI and again on every release tag.
- The formula is exercised end-to-end (build from source + `brew test`) in the
  bump PR before it merges.
- First release (v0.2.0) is validated manually: `brew install
  precisionnutrition/tap/frogger`, `frogger --help`, and a smoke command.

## One-time manual setup (Alaina)

1. Create the `PrecisionNutrition/homebrew-tap` repo (public).
2. On pypi.org, add a *pending* trusted publisher for `frogger-cli`:
   repo `PrecisionNutrition/frogger`, workflow `release.yml`, environment `pypi`.
3. Create a fine-grained PAT (or GitHub App) with contents and PR write access on
   the tap repo; store it as `TAP_DISPATCH_TOKEN` in the frogger repo.

## Out of scope

- homebrew-core submission (revisit if the tool gains outside adoption).
- Linux packages, standalone binaries (PyInstaller), and version schemes beyond
  simple tags.
