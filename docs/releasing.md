# Release runbook

The intended repository is `kri-k/flagcatalog`. The first release remains **unreleased**
until these steps succeed. Do not treat local checks as a green hosted CI run.

## One-time account setup (maintainer)

1. Create and verify separate accounts at https://pypi.org/account/register/ and
   https://test.pypi.org/account/register/. Configure the required two-factor authentication.
2. In each service's publishing settings, add a **pending Trusted Publisher**:
   - Project name: `flagcatalog`
   - Owner: `kri-k`
   - Repository: `flagcatalog`
   - Workflow filename: `release.yml`
   - Environment: `testpypi` on TestPyPI, `pypi` on PyPI.
3. In GitHub, create matching environments `testpypi` and `pypi`. Restrict releases
   to version tags and enable reviewer approval for production when available.
4. Enable GitHub Pages with **GitHub Actions** as its source; run Documentation.
5. Enable private vulnerability reporting in the GitHub repository settings.

No PyPI tokens belong in the repository or chat. OIDC credentials are issued by
Trusted Publishing only for the configured repository/workflow/environment.

## Release candidate

1. Confirm the version in `pyproject.toml`, update the changelog with the actual
   release date, commit all intended changes and push a matching `v0.1.0` tag.
2. Run **Release** on that tag with `registry: testpypi`. The workflow runs CI first,
   checks tag/version consistency, and publishes the tested distribution artifacts.
3. In a fresh environment, install the exact wheel from TestPyPI with `--no-deps`:

   ```sh
   python -m pip install --index-url https://test.pypi.org/simple/ --no-deps flagcatalog==0.1.0
   flagcatalog --help
   ```

4. Generate all three formats and run their freshness checks against an application.
5. Only after this succeeds, run **Release** on the same tag with `registry: pypi`.
6. Verify installation from PyPI, publish release notes, and update the README's
   pre-release installation note.

PyPI release files cannot simply be overwritten. If a published candidate needs
code changes, choose a new version and tag instead of force-moving an existing tag.
