# Releasing frogger

## Steps

1. Bump `version` in `pyproject.toml` and commit to `main`.
2. Tag and push:

   ```bash
   git tag v<X.Y.Z>
   git push origin main v<X.Y.Z>
   ```

3. The `Release` workflow runs tests, builds, publishes `frogger-cli` to PyPI
   via trusted publishing, then dispatches a bump to
   `PrecisionNutrition/homebrew-tap`, whose workflow updates and tests the
   formula and merges the bump PR.

The tag must match the `pyproject.toml` version; the workflow fails otherwise.

## Manual recovery

If the tap bump fails or is missed, run the tap repo's `Bump frogger` workflow
manually (workflow_dispatch) with the version number.

## One-time setup (for reference)

- PyPI trusted publisher for `frogger-cli`: repo `PrecisionNutrition/frogger`,
  workflow `release.yml`, environment `pypi`.
- GitHub environment `pypi` in this repo.
- Secret `TAP_DISPATCH_TOKEN`: fine-grained PAT with contents and pull-request
  write access on `PrecisionNutrition/homebrew-tap`.
