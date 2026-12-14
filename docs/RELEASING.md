# Releasing RepoMedic

This project uses GitHub Releases and PyPI Trusted Publishing. No long-lived PyPI API token should be stored in GitHub.

## One-time PyPI setup

Before the first public release, sign in to the PyPI account that will own the project and configure a **pending publisher** for a new project:

- Owner: `Sala7Ab`
- Repository: `repomedic`
- Workflow filename: `publish.yml`
- GitHub Actions environment: `pypi`

Use PyPI's **Publishing** / **Add a new pending publisher** flow. The pending publisher lets the first trusted workflow upload create the project. Do not create a PyPI API token for this workflow.

The package name `repomedic` has not been confirmed as accepted by PyPI. Public search results and a missing project page are not a guarantee: PyPI applies additional name-similarity and reserved-name checks during first registration. The first upload is the authoritative check. If PyPI rejects the name, choose a distinct distribution name and update `pyproject.toml`, installation instructions, and release metadata together before retrying.

## Release procedure

1. Confirm the intended version in `pyproject.toml` and `CHANGELOG.md` match.
2. Ensure the default branch CI and package-build jobs are green.
3. Create a GitHub Release for the matching version tag (for example, `v0.2.0` only if that version is still unreleased and the changelog is accurate).
4. Publishing the GitHub Release triggers `.github/workflows/publish.yml`.
5. The workflow builds wheel and source distributions, then publishes them using OIDC through PyPI Trusted Publishing.
6. Verify the resulting project page and install the published version in a clean environment.

## Security model

- The build job has read-only repository access.
- Only the publish job receives `id-token: write`.
- The publish job is restricted to the `pypi` GitHub environment.
- Do not add PyPI passwords or API tokens to repository secrets.
- A GitHub Release is a publishing event: create it only after reviewing the version and release notes.
