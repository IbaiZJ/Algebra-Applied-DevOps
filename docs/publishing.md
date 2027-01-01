# Publishing

What the project publishes, how it gets there and how to use it. The version numbers are explained in [versioning.md](versioning.md), and the exercises of the lab are in [publishing-lab.md](publishing-lab.md).

## Artifacts

| Artifact | Address |
|----------|---------|
| API | [`ghcr.io/ibaizj/algebra-applied-devops/hospital-backend`](https://github.com/IbaiZJ/Algebra-Applied-DevOps/pkgs/container/algebra-applied-devops%2Fhospital-backend) |
| Web interface | [`ghcr.io/ibaizj/algebra-applied-devops/hospital-frontend`](https://github.com/IbaiZJ/Algebra-Applied-DevOps/pkgs/container/algebra-applied-devops%2Fhospital-frontend) |

- **Why Docker images:** they contain the application with everything it needs, and Docker is the only requirement to run them. The project has no library for other developers, so it does not publish packages.
- **Why GHCR:** the code is already in GitHub, so the pipeline can publish with its own temporary token and no password has to be stored. The images are public, like the code.

## Pipeline

```mermaid
flowchart LR
    main[merge into main] --> ci[ci.yml: build and test] --> sha[image with the commit SHA]
    sha -->|automatic| dev[dev]
    sha -->|tag v0.2.0-rc.1| rc[rc]
    sha -->|tag v0.2.0 + approval| release[release]
```

1. [ci.yml](../.github/workflows/ci.yml) builds the two images once, tests them and uploads them with the commit SHA as their name. That name means that the commit passed all the tests. Then it adds the names of the dev channel.
2. [release.yml](../.github/workflows/release.yml) starts with a `v*` tag. It does not build anything. It checks that both images of that commit exist, adds the new names and creates the GitHub Release with its notes.

If the commit of the tag never passed the pipeline in `main`, the release fails and nothing is published. Pull requests never publish.

`docker buildx imagetools create` adds the names. It needs `--prefer-index=false`, because by default it puts the image inside a new index and the digest changes.

## Use a published version

To deploy a version in an environment, with checks and a way to go back, use the scripts of [deployment.md](deployment.md). To only try it, Compose can run the published images instead of building them. `VERSION` chooses the version, for example `0.2.0` for production or `0.2.0-rc.1` for a test. As always, `.env` needs the password of the database.

PowerShell:

```powershell
$env:IMAGE_PREFIX = "ghcr.io/ibaizj/algebra-applied-devops/"
$env:VERSION = "0.2.0"
docker compose pull
docker compose up --no-build --detach
Remove-Item Env:IMAGE_PREFIX, Env:VERSION
```

Bash:

```bash
export IMAGE_PREFIX=ghcr.io/ibaizj/algebra-applied-devops/ VERSION=0.2.0
docker compose pull
docker compose up --no-build --detach
unset IMAGE_PREFIX VERSION
```

## Credentials and permissions

| Credential | Where it is stored | Who can use it |
|------------|--------------------|----------------|
| `GITHUB_TOKEN` | Nowhere: GitHub creates it for each job, and it stops working when the job ends | The publishing jobs, with `packages: write`. Only the job that creates the GitHub Release has `contents: write` |

There is no other secret. Two [environments](https://github.com/IbaiZJ/Algebra-Applied-DevOps/settings/environments) limit when it can be used:

| Environment | Channels | Rules |
|-------------|----------|-------|
| `test` | dev and rc | None |
| `production` | release | It waits for my approval, and only accepts `v*` tags |

A ruleset does not allow moving or deleting the `v*` tags.

## If a credential is leaked

- **`GITHUB_TOKEN`:** cancel the workflow run, because the token stops working when its job ends. Then review the versions published in that time and delete the ones that I did not create.
- **A personal access token** used from a computer: delete it in *Settings > Developer settings > Personal access tokens*, which has an immediate effect. Then review the *Security log* and the published versions, and create a new token with fewer permissions and an expiry date.
- **In both cases,** find out how it was leaked. Deleting it from the last commit is not enough, because it is still in the Git history.

## If a release is wrong

1. **Go back.** Follow the [rollback procedure](deployment.md#rollback-procedure).
2. **Correct it** with a pull request and publish a new `PATCH` version. The published version is never replaced, because somebody may already be using it.
3. **Warn** in the GitHub Release: mark it as *pre-release* and write which version to use.
4. **Delete the image** only if it is dangerous, for example if it contains a secret. `latest`, `0.2` and `0` already point to the correct version after step 2.
