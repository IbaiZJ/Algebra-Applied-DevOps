# Deployment

How a published version is put in an environment, how it is checked and how to go back. The versions and the images are explained in [versioning.md](versioning.md) and [publishing.md](publishing.md). The exercises of the lab are in [delivery-lab.md](delivery-lab.md).

**If something is wrong in production now, go to [Rollback procedure](#rollback-procedure).**

## Environments

| Environment | Strategy | Address | Where | Who deploys |
|-------------|----------|---------|-------|-------------|
| `test` | Regular: stop the old version and start the new one | http://localhost:8081 | My computer | Me, with [deploy/test/deploy.sh](../deploy/test/deploy.sh) |
| `prod` | Blue-green: prepare the new version next to the old one, and switch | http://localhost:8080 | My computer | Me, with [deploy/prod/deploy.sh](../deploy/prod/deploy.sh) |
| Temporary | Blue-green, with the scripts of `prod` | Not reachable | A GitHub runner, for less than a minute | The pipeline, after each merge into `main` |

There is no public server yet. Each environment is a separate Compose project with its own database and password, so they do not share any data. They do not build anything: they download the images that passed the tests. Only the web interface can be reached from outside, never the API or the database.

```mermaid
flowchart LR
    users[users] --> router[nginx :8080]
    router -->|live| green[green: web + API 0.2.1]
    router -.->|idle| blue[blue: web + API 0.2.0]
    green --> db[(PostgreSQL)]
    blue --> db
```

## Deploy a version

The scripts need Bash. On Windows, use Git Bash.

```bash
# test: copy .env.example to .env and choose a password the first time
deploy/test/deploy.sh 0.2.1

# prod: start.sh only the first time
deploy/prod/start.sh 0.2.0
deploy/prod/deploy.sh 0.2.1
```

| Step | `test` | `prod` |
|------|--------|--------|
| 1 | Stop the old version, update the tables and start the new version | Update the tables |
| 2 | Wait for the health checks | Start the new version in the idle colour and wait for the health checks |
| 3 | Smoke test | Smoke test of the idle colour, through its own port |
| 4 | Write the version in `.deployed` | Send the users to the new version and write the colour in `.live` |
| If it fails | Start the previous version again | Nothing changes for the users |

The health checks say that the processes have started. The **smoke test** says that they work together: it opens the application with an invalid session, so the web has to ask the API, and the API has to ask the database. With the API stopped, the web still answers 200, but the smoke test fails.

## Why these strategies

| Criterion | Situation in this project | Consequence |
|-----------|---------------------------|-------------|
| Tolerance to downtime | Reception and doctors use it during the day, and the target is 99.5% availability ([NFR-11](planning/02-Requirements-analysis.md)) | No interruptions in `prod`. In `test` nobody is affected |
| Risk of a release | Few releases, and each one contains several changes | The old version has to stay ready to go back at once |
| Compatible versions | The two versions share the database for a moment | Every migration has to work with the previous version |
| Resources | The web and the API are small | Two copies are affordable. The database is not duplicated |
| Team size | One person | One command to deploy and one to go back. Nothing to watch for hours |
| Experiments | None are planned | A/B testing is not needed |

**Regular in `test`.** It is the simplest one, and an interruption there has no cost.

**Blue-green in `prod`.** The new version is checked before anybody uses it, and the old one stays running.

**Strategies that I did not choose:**

- **Canary.** It limits the damage of an error better than blue-green, but it needs a lot of traffic. The requirements expect up to 50 users at the same time ([NFR-08](planning/02-Requirements-analysis.md)), so 5% is two or three people, and that is not enough to decide anything. I would change with hundreds of users and with the monitoring of T-E6.6.
- **Rolling.** It makes sense with many copies of the application, and there is only one. I would change if the application ran in Kubernetes or needed several copies.
- **A/B testing.** It compares two designs, and it does not make a deployment safer. I would use it to choose between two versions of a screen, with enough users.

**Accepted cost.** Blue-green changes all the users at once. An error that the checks do not detect reaches everybody, and somebody has to notice it and go back.

## Changes in the database

Both colours use the same database, and the migrations run while the old version is still working. For this reason a migration can never break the previous version. A change that is not compatible is divided into several releases (**expand / contract**). For example, to divide `full_name` into first name and surname:

| Release | Change | Can the previous version work? |
|---------|--------|--------------------------------|
| 1. Expand | Add the two new columns, which can be empty. The application writes the old and the new ones | Yes, it ignores the new columns |
| 2. Move | Copy the data of the old rows. The application reads the new columns and still writes the old one | Yes, `full_name` is up to date |
| 3. Stop using it | `full_name` can be empty, and the application no longer writes it | Yes, release 2 reads the new columns |
| 4. Contract | Delete `full_name` | Yes, release 3 does not use it |

The pipeline checks a part of this: it updates the database of the last release while that version is serving users, and any failed request stops it.

## Evidence

Measured on my computer with [probe.sh](../deploy/probe.sh), which asks for the application several times per second. `0.2.2-broken` is a local image that starts but does not answer.

| Deployment | `test` (regular) | `prod` (blue-green) |
|------------|------------------|---------------------|
| Good version | **14.2 s without service** | **No interruption** |
| Broken version | **89.4 s without service**, until the previous version is back | **No interruption**: it was refused |
| Go back to the previous version | It is another deployment, with its interruption | **No interruption**, in about 2 s |

Regular deployment. Each line is a group of equal answers:

```text
TEST 1: deploy 0.2.0
   10 × 0.2.1 ok
    5 × 0.2.1 error           the API has stopped
    7 × no-answer             the web has stopped
   15 × 0.2.0 ok
TEST 2: deploy 0.2.2-broken
    4 × 0.2.0 ok
    3 × 0.2.0 error
  145 × no-answer             the broken version, and the start of the previous one
   11 × 0.2.0 ok
--- interruptions: 2 ---
14.2 s without service
89.4 s without service
```

Blue-green deployment:

```text
PROD 1: deploy 0.2.0
   57 × 0.2.1 ok
   15 × 0.2.0 ok
PROD 2: go back to 0.2.1
    9 × 0.2.1 ok
PROD 3: deploy 0.2.2-broken
  146 × 0.2.1 ok              "The web of 0.2.2-broken is not healthy. The users stay in green"
--- interruptions: 0 ---
```

## Pipeline

After the dev images are published, the job `deploy and verify` of [ci.yml](../.github/workflows/ci.yml) repeats the deployment in an empty machine:

1. It starts production with the last release.
2. With the probe running, it deploys the images of the new commit with the same scripts.
3. It fails if any request failed.
4. It deletes the environment.

The first run is [here](https://github.com/IbaiZJ/Algebra-Applied-DevOps/actions/runs/53182103904). A failure does not affect any user, because my `prod` does not change. It means that the commit must not become a release until it is corrected.

This is continuous **delivery**: every version is ready to be deployed, but a person decides when.

## Rollback procedure

For a person who is alone at 3 a.m. Use Git Bash in the folder `deploy/prod`.

**1. See what is running**

```bash
cat .live                  # the colour that the users see
grep _VERSION .env         # the version of each colour
docker compose ps          # everything must be "Up", and the two colours "healthy"
```

**2. Go back**

- **If the other colour is healthy and has the last good version,** which is the normal case after a deployment:

  ```bash
  ./switch.sh blue         # or green: the colour that is NOT in .live
  ```

- **If it has another version,** for example one that was refused, deploy the last good version again. It takes about half a minute and the users stay where they are until it is ready:

  ```bash
  SKIP_MIGRATIONS=yes ./deploy.sh 0.2.0
  ```

  `SKIP_MIGRATIONS` is necessary because an old version does not know the newest migrations and would stop. The database does not go back, and this is safe because every migration works with the previous version. The list of versions is in the [releases](https://github.com/IbaiZJ/Algebra-Applied-DevOps/releases).

**3. Check that it worked**

```bash
../probe.sh http://localhost:8080      # all the lines must say "ok". Ctrl+C to stop
```

Then open http://localhost:8080 and sign in.

**4. If it still fails,** the problem is probably not the version. Look at the logs, and do not delete anything. Never use `docker compose down --volumes`, because it deletes the data.

```bash
docker compose logs --tail 50 router database backend-blue backend-green
```

**5. The next day,** open a bug issue and correct it with a new `PATCH` version. The published version is never replaced.

In `test`, `deploy/test/deploy.sh` goes back automatically if the new version fails.

## Known limits

- **No HTTPS.** It only runs on my computer. On a server, remove `COOKIE_SECURE: "false"` and add a certificate to the router (NFR-04).
- **Forms opened before the switch.** Next.js gives new identifiers to the forms in each build. If somebody has the sign-in page open during the switch, the form fails and the page has to be loaded again. Building always with the same `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` avoids it, and it would have to be a secret of the pipeline.
- **One computer.** If it stops, the two colours stop. Blue-green protects from a bad version, not from a broken server.
