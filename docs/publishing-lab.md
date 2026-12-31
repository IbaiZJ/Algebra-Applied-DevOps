# Lab 8 report: publishing artifacts

| Repository | What it publishes |
|------------|-------------------|
| [testing-demo](https://github.com/IbaiZJ/testing-demo) | The LendIt image (Java) in GHCR and Docker Hub |
| [publish-demo](https://github.com/IbaiZJ/publish-demo) | A small library as a NuGet, a Maven and an npm package |
| This repository | The two images of the hospital application, described in [publishing.md](publishing.md) |

## Task 0: Preparation

`publish-demo` contains the late fee calculation in C#, Java and JavaScript. The tests cover the limits of the rule (14 and 15 days, 33 and 34 days) and pass in the three languages: 7 in C#, 7 in Java and 3 in JavaScript. The SDKs are not installed on my computer, so I ran the tests in containers.

## Task 1: Versioning

The rules are in [versioning.md](https://github.com/IbaiZJ/publish-demo/blob/main/docs/versioning.md). `version.sh`, with `v1.0.0` as the last tag:

| Event | Result |
|-------|--------|
| Push to `main`, run 57 | `1.1.0-dev.57`, channel `dev` |
| Tag `v1.1.0-rc.1` | `1.1.0-rc.1`, channel `rc` |
| Tag `v1.1.0` | `1.1.0`, channel `release` |
| Tag `v1.1` | Error: the tag is not `vMAJOR.MINOR.PATCH` |

### Questions

1. **Why must a release be immutable?** Because the version is the only way to know what somebody is running. If `1.1.0` could be published again with other content, two servers with "the same version" would run different code, and an error could appear in one of them only. It would also let an attacker replace a good release with a malicious one without anybody noticing.
2. **Why is `latest` a bad choice for a deployment?** A server with `latest` installs one version on Monday. On Wednesday a new version is published and on Friday the server restarts: it now runs the new version, although nobody decided to update it. If it fails, going back is difficult, because the file still says `latest` and does not show which version worked.
3. **Why does `1.1.0-rc.1` sort before `1.1.0`?** Because it is a test of a version that does not exist yet. NuGet and npm use this order: people who ask for the stable version never receive the candidate, and people who tried the candidate see `1.1.0` as an update.
4. **What is the weakness of the script?** After `v1.3.0-rc.1` it removes the `-rc.1` and adds one to MINOR, so the next development build is `1.4.0-dev.N`, although `1.3.0` has not been released. It also always increases MINOR, even if the change is only a fix. MinVer counts the commits after the last tag, and after a pre-release tag it continues with that same version. semantic-release reads the commit messages: `fix:` increases PATCH, `feat:` increases MINOR and a breaking change increases MAJOR.

## Task 2: Docker images

### The same image in every channel

The image is built and tested once in `main`, and uploaded with the commit SHA as its name. The dev, rc and release channels only add names to it. The digest is the same in the four places, also in the other registry:

| Image | Digest |
|-------|--------|
| GHCR `0.3.0-dev.13` | `sha256:d1fcf2b6442c…` |
| GHCR `0.3.0-rc.1` | `sha256:d1fcf2b6442c…` |
| GHCR `0.3.0` | `sha256:d1fcf2b6442c…` |
| Docker Hub `0.3.0` | `sha256:d1fcf2b6442c…` |

![All the names of the channels on one image in GHCR](images/lab8-ghcr-tags.png)

![Summary of the pipeline with the digests of the dev channel](images/lab8-dev-digests.png)

![Release tags in Docker Hub](images/lab8-dockerhub.png)

Pipeline runs: [dev](https://github.com/IbaiZJ/testing-demo/actions/runs/52339297175), [rc](https://github.com/IbaiZJ/testing-demo/actions/runs/52387412937) and [release](https://github.com/IbaiZJ/testing-demo/actions/runs/52387631304).

I changed two things in the workflow of the instructions:

- **`--prefer-index=false` in `imagetools create`.** Without it, Docker puts a single image inside a new index, and the digest changes. I found it when testing the command with a local registry.
- **The copy to Docker Hub also uses `imagetools create`** instead of `pull`, `tag` and `push`. It copies the image between registries without changing it.

### Approval and untested commits

A release waits for my approval in the `production` environment. The screenshot is from `publish-demo`, which has the same configuration:

![GitHub asks for the approval of the production environment](images/lab8-approval.png)

I also created the tag `v0.4.0-rc.1` on a commit that had never been in `main`. The [release failed](https://github.com/IbaiZJ/testing-demo/actions/runs/52388648869), because there was no tested image for it:

![The release of an untested commit fails](images/lab8-untested-commit.png)

I could not see the last experiment, a denied download of the `dev` image without login. The package has been public since Lab 7, and GitHub does not allow making a public package private again. To keep the test versions private, they would need their own private package.

### Vulnerability scan

Trivy looks for known vulnerabilities in everything that the image contains. The pipeline stops if there is one that is HIGH or CRITICAL and already has a fix.

| Image | Findings (all HIGH) | Where |
|-------|---------------------|-------|
| `demo-java:naive` (Lab 6) | 13 | 6 in Ubuntu packages, 5 in `pebble`, 2 in Maven libraries |
| LendIt on Ubuntu | 11 | 6 in Ubuntu packages, 5 in `pebble` |
| LendIt on Alpine | 19 | `busybox`, `openssl` and `sqlite` |
| LendIt on Alpine with updated packages | 0 | - |

My application and its libraries had no findings: everything came from the base image. The naive image has two more because it still contains Maven, which is not needed to run the application.

The pipeline blocked the image twice ([Ubuntu](https://github.com/IbaiZJ/testing-demo/actions/runs/52336425108), [Alpine](https://github.com/IbaiZJ/testing-demo/actions/runs/52337214574)) although all the tests passed. Changing the base image was not enough, because it had been published before the fixes. The solution was `apk upgrade` in the Dockerfile ([success](https://github.com/IbaiZJ/testing-demo/actions/runs/52338317063)).

The scanner itself has a fixed version, never `latest`. In March 2026 attackers published malicious images of Trivy in Docker Hub, and `latest` was one of them ([Docker's report](https://www.docker.com/blog/trivy-supply-chain-compromise-what-docker-hub-users-should-know/)).

### Questions

1. **Why does `release.yml` not build the image?** To guarantee that production receives exactly what was tested. A new build could include a different base image or library. The cost is that the image does not know its final version, because it is decided later. In my images the version label contains the commit SHA, which is always correct, and the version number is only in the tag.
2. **Why is `imagetools create` better than `pull`, `tag` and `push`?** It only writes a new name in the registry. Nothing is downloaded or uploaded again, so it is faster and the content cannot change on the way.
3. **Which secrets exist?**

   | Secret | Where it is stored | Who can read it |
   |--------|--------------------|-----------------|
   | `DOCKERHUB_TOKEN` | `production` environment | Only the jobs of that environment, after the approval |
   | `GITHUB_TOKEN` | Nowhere, it is created for each job | Every job, with only the permissions that the job asks for |

4. **What could an attacker with access to a feature branch do?** They could change the workflow in that branch and use a `GITHUB_TOKEN` with permission to write packages, so they could upload images to GHCR. They could not read `DOCKERHUB_TOKEN` or publish in Docker Hub, because the `production` environment only accepts `v*` tags and needs my approval. They could not change `main` either, because its ruleset requires a pull request with the checks passed. A person who can also create tags could start a release, but it would still wait for the approval.
5. **What is the risk of the floating tags?** `1`, `1.1` and `latest` change without warning, so the same command can install different versions on different days. They are useful to try the newest version. The exact versions exist for deployments, where the result must be repeatable.

## Task 3: Native packages

The [workflow](https://github.com/IbaiZJ/publish-demo/blob/main/.github/workflows/publish-packages.yml) tests the three libraries, and publishes them in GitHub Packages only if all the tests pass. A pull request only runs the tests. Runs: [dev](https://github.com/IbaiZJ/publish-demo/actions/runs/52393683791), [rc](https://github.com/IbaiZJ/publish-demo/actions/runs/52394938154) and [release](https://github.com/IbaiZJ/publish-demo/actions/runs/52395223008/attempts/1).

![Versions of the npm package: latest is 1.1.0, although 1.2.0-dev.6 is newer](images/lab8-packages.png)

Two [consumer projects](https://github.com/IbaiZJ/publish-demo/tree/main/consumers) install the packages:

| Command | Version received |
|---------|------------------|
| `npm install @ibaizj/lendit-pricing` | `1.1.0` |
| `npm install @ibaizj/lendit-pricing@next` | `1.1.0-rc.1` |
| `npm install @ibaizj/lendit-pricing@dev` | `1.2.0-dev.6` |
| `dotnet add package LendIt.Pricing` | `1.1.0` |
| `dotnet add package LendIt.Pricing --prerelease` | `1.2.0-dev.6` |

```text
dist-tags = { dev: '1.2.0-dev.6', latest: '1.1.0', next: '1.1.0-rc.1' }
```

**Why are packages built again for each version, and images are not?** The version of a package is written inside its files: in the `.nuspec` of the `.nupkg`, in the `pom.xml` and the file name of the Maven artifact, and in the `package.json` of the npm package. Changing it means creating another file. The version of an image is only a name in the registry. That is why the rc and the release of a package must come from the same commit.

### Questions

1. **Where is the version, and where does the pipeline set it?**

   | Package | Field | Set by |
   |---------|-------|--------|
   | NuGet | `<Version>` in the `.csproj`, copied to the `.nuspec` | `dotnet pack -p:Version=…` |
   | Maven | `<version>` in the `pom.xml` | `versions:set -DnewVersion=…` |
   | npm | `version` in `package.json` | `npm version …` |

2. **How do consumers ask for the test versions?** In NuGet with `--prerelease` or the exact version, in Maven by writing the exact version, and in npm with a tag such as `@next`. npm has the most dangerous default: `npm publish` uses the tag `latest` if nothing else is said, so forgetting `--tag` can give an unfinished version to everybody. In NuGet, the version number itself is enough to keep it apart.
3. **Why does GitHub Packages ask for a login to read a public package?** It is how these GitHub registries work: they need a token for every download. The cost is that each user needs a GitHub account and a token, also in their pipelines, only to install a library. For an open-source library I would use nuget.org, Maven Central and npmjs.com, which allow anonymous downloads.
4. **What does `files` protect against?** It is a list of what enters the package. Without it, npm includes almost everything in the folder, and a file with a token or internal tests could be published by mistake.
5. **What is dependency confusion?** An attacker publishes in a public registry a package with the same name as a private one, and the build installs the malicious one. In NuGet, package source mapping prevents it: in my [nuget.config](https://github.com/IbaiZJ/publish-demo/blob/main/consumers/dotnet/nuget.config), `LendIt.*` can only come from GitHub. In npm, the equivalent is a scope linked to one registry: `@ibaizj:registry=https://npm.pkg.github.com`.

## Task 4: Self-hosted registries

Both registries ran in Docker on my computer, with random passwords, and were deleted at the end.

### Docker registry

| Experiment | Result |
|------------|--------|
| Without protection: push and read the list of images | Allowed, for anybody |
| With TLS and passwords: push without login | Rejected: `no basic auth credentials` |
| Push as `ci-user` | Allowed |
| Pull as `deploy-user` | Allowed |
| Read the list without password | Rejected: 401 |
| Read the list without trusting the certificate | Rejected by the client |
| Plain HTTP | Rejected: 400 |
| **Push as `deploy-user`**, who should only read | **Allowed** |

I did not add the certificate to Windows. Docker accepts any certificate from `localhost`, so I checked it with `curl`, which only connected when it received the certificate.

1. **Why is the last result a problem?** The production server has the password of `deploy-user`. If somebody attacks that server, they can use the password to replace the images with malicious ones, and all the servers that download them would be infected. `htpasswd` knows who the user is, but not what each user is allowed to do.
2. **Three ways to add real permissions:** a token service, which gives each user a token for specific actions; a reverse proxy that only allows `GET` and `HEAD` to the users that read; or a registry with roles, such as Harbor, Nexus or Artifactory. For a team I would choose the last one, because the permissions are configured and not programmed.

### Use from a pipeline

These steps would publish the tested image. I did not run them:

```yaml
- uses: docker/login-action@v3
  with:
    registry: registry.example.com
    username: ${{ secrets.REGISTRY_USER }}
    password: ${{ secrets.REGISTRY_PASSWORD }}

- name: Push the tested image
  run: |
    docker tag "$IMAGE:$GITHUB_SHA" "registry.example.com/lendit/java:$VERSION"
    docker push "registry.example.com/lendit/java:$VERSION"
```

**Why must a self-hosted runner never run pull requests of public repositories?** Anybody can open a pull request, and it can change the workflow or the tests. That code would run on my own machine, with access to its files, its saved credentials and the local network. A GitHub-hosted runner is a new machine that is deleted after each job.

### Clean-up policy

| Channel | What is kept |
|---------|--------------|
| dev | The last 20 versions and everything newer than 14 days |
| rc | Until 30 days after its release |
| release | Always. A version with a serious vulnerability is marked as withdrawn |

Deleting a version in the registry only removes its name. The disk space is recovered when the garbage collector runs, so it would be scheduled every week, while nobody is pushing images.

### npm registry (Verdaccio)

| Experiment | Result |
|------------|--------|
| Read the package without login | Rejected: `E401` |
| Publish `1.0.0` as `latest` and `1.1.0-rc.1` as `next` | Allowed |
| Promote the candidate with `npm dist-tag add` | `latest` changed from `1.0.0` to `1.1.0-rc.1` without publishing again |
| Look up a public package (`is-odd`) | Allowed, through Verdaccio |
| Ask for `@ibaizj/does-not-exist` | Rejected: 404 |
| Register a new user with `max_users: -1` | Rejected: `user registration disabled` |

The log shows that Verdaccio asked npmjs.org for `is-odd`, but never for a package of `@ibaizj`. The configuration has no `proxy` for that scope, so a package with the same name in the public registry cannot enter.

## Task 5: My own project

The two images of the hospital application use the same process:

| Image | `0.2.0-dev.23`, `0.2.0-rc.1`, `0.2.0` and `latest` |
|-------|------------------------------------------------------|
| [`hospital-backend`](https://github.com/IbaiZJ/Algebra-Applied-DevOps/pkgs/container/algebra-applied-devops%2Fhospital-backend/versions) | `sha256:7a8aca85c4d8…` |
| [`hospital-frontend`](https://github.com/IbaiZJ/Algebra-Applied-DevOps/pkgs/container/algebra-applied-devops%2Fhospital-frontend/versions) | `sha256:646d963057bf…` |

The four names of each image have the same digest, so the release is the image that passed the tests. It was published after my approval in the [release run](https://github.com/IbaiZJ/Algebra-Applied-DevOps/actions/runs/52837406380), which also created the [GitHub Release](https://github.com/IbaiZJ/Algebra-Applied-DevOps/releases/tag/v0.2.0).

- [versioning.md](versioning.md): version numbers, channels and who can create a release.
- [publishing.md](publishing.md): artifacts, pipeline, credentials, how to use a version and what to do if something goes wrong.
- Workflows: [ci.yml](../.github/workflows/ci.yml) and [release.yml](../.github/workflows/release.yml).
- Work items: [#138](https://github.com/IbaiZJ/Algebra-Applied-DevOps/issues/138), [#140](https://github.com/IbaiZJ/Algebra-Applied-DevOps/issues/140) and [#142](https://github.com/IbaiZJ/Algebra-Applied-DevOps/issues/142).

The instructions ask for `v0.1.0`, but that version already existed from Lab 4, so this release is `v0.2.0`.
