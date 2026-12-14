# Releasing RepoMedic Local

This project uses GitHub Releases and PyPI Trusted Publishing. No long-lived PyPI API token should be stored in GitHub.

## One-time PyPI setup

Before the first public release, sign in to the PyPI account that will own the project and configure a **pending publisher** for a new project:

- PyPI project/distribution name: `repomedic-local`
- Owner: `Sala7Ab`
- Repository: `repomedic`
- Workflow filename: `publish.yml`
- GitHub Actions environment: `pypi`

The pending publisher must use the exact distribution name `repomedic-local`. If the earlier pending publisher was created for `repomedic`, replace it with this new project name before publishing. A pending publisher does not reserve a project name; the first successful trusted upload creates the project. Do not create a PyPI API token for this workflow.

## Release procedure

1. Confirm the intended version in `pyproject.toml` and `CHANGELOG.md` match.
2. Ensure the default branch CI and package-build jobs are green.
3. Create a GitHub Release for the matching version tag (for example, `v0.2.0` only if that version is still unreleased and the changelog is accurate).
4. Publishing the GitHub Release triggers `.github/workflows/publish.yml`.
5. The workflow builds wheel and source distributions, then publishes them using OIDC through PyPI Trusted Publishing.
6. Verify the resulting project page at https://pypi.org/project/repomedic-local/ and install the published version in a clean environment.

## Security model

- The build job has read-only repository access.
- Only the publish job receives `id-token: write`.
- The publish job is restricted to the `pypi` GitHub environment.
- Do not add PyPI passwords or API tokens to repository secrets.
- A GitHub Release is a publishing event: create it only after reviewing the version and release notes.
