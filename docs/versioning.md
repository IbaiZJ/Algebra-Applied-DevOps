# Versioning

## What has a version

The application is published as two Docker images, the API (`hospital-backend`) and the web interface (`hospital-frontend`). Both always have the same version, because they are built and tested together. An API of one version with a web interface of another is a combination that nobody has tested.

## Scheme

The numbers follow [Semantic Versioning](https://semver.org), `MAJOR.MINOR.PATCH`:

| Part | It increases when | Example |
|------|-------------------|---------|
| MAJOR | Updating needs manual work, or something that people used disappears | A required variable of `.env` changes its name |
| MINOR | There is something new, and the rest still works the same | The receptionist can register patients |
| PATCH | A bug is fixed | The sign-in form does not show the error message |

Before `1.0.0` the product is not complete. When a version is created is explained in the [release rules](branching-strategy.md#4-release-rules).

## Channels

| Channel | Created by | Version | Moving tag | Used for |
|---------|------------|---------|------------|----------|
| dev | Merge into `main` | `0.2.0-dev.57` | `dev` | Trying the newest changes |
| rc | Git tag `v0.2.0-rc.1` | `0.2.0-rc.1` | `rc` | The last review before a release |
| release | Git tag `v0.2.0` | `0.2.0` | `0.2`, `0` and `latest` | Production |

The three channels are published in the GitHub Container Registry (GHCR). A pull request never publishes anything.

An image is built only once, when its commit arrives in `main`. The channels are names that are added to that same image, so its digest does not change from `dev` to `release`.

## How the version is calculated

[version.sh](../.github/scripts/version.sh) reads it from Git, and nobody writes it by hand:

- **With a tag**, the version is the name of the tag without the `v`. A tag with another format, such as `v0.2`, stops the pipeline.
- **Without a tag**, it is the next MINOR version with `-dev.` and the number of the workflow run.

After a tag such as `v0.2.0-rc.1`, the script gives `0.3.0-dev.N` to the next development image, although `0.2.0` has not been released yet. The number is one MINOR version ahead until the release, but it never repeats a published version.

## Fixed and moving names

| Name | Can it change? |
|------|----------------|
| Commit SHA and exact versions (`0.2.0`, `0.2.0-rc.1`, `0.2.0-dev.57`) | No |
| Git tags `v*` | No. A ruleset does not allow moving or deleting them |
| `dev`, `rc`, `0.2`, `0` and `latest` | Yes. They point to the newest image of their channel |

A deployment must use an exact version or a digest. With `latest`, two servers can run different code under the same name.

## Who can create a release

Only the owner of the repository, after reviewing the release candidate. The publication also waits for an approval in GitHub. A wrong release is never replaced: it is corrected with a new PATCH version.
