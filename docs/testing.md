# Testing

How the application is tested, what blocks a merge and which tests each user story has or will have. The practice exercises of the lab are in [testing-lab.md](testing-lab.md).

## Levels

| Level | Tools | What is real | Where | Tests |
|-------|-------|--------------|-------|-------|
| Unit | pytest | Only the rule being tested; the database is replaced by a fake | `src/backend/tests/unit` | 41 |
| Integration | pytest, Testcontainers | The API and a temporary PostgreSQL, the same version as in Compose | `src/backend/tests/integration` | 17 |
| End-to-end (API) | Playwright | The containers, called through HTTP | `src/frontend/e2e/api-journey.spec.ts` | 1 |
| Browser (UI) | Playwright, Chromium | The containers, used through the web page | `src/frontend/e2e` | 11 |
| Manual | A person | The complete application | A comment in the test issue | - |

The commands are in the README of the [backend](../src/backend/README.md) and of the [frontend](../src/frontend/README.md).

## Test plan

### US-01 - Sign in and receive role-appropriate access

| Acceptance criterion | Unit | Integration | E2E and browser |
|----------------------|------|-------------|-----------------|
| The three roles can sign in | `test_authentication` | `test_each_role_can_sign_in_and_see_its_own_account` | API journey; sign-in with only the keyboard |
| Wrong credentials are rejected | `test_authentication`, `test_passwords` | `test_wrong_credentials_give_the_same_error` | Wrong password, unknown username and empty form |
| Without a session, access is denied | `test_access` | `test_a_request_without_a_session_is_rejected` | A visitor is sent to the sign-in page; the same happens after signing out |
| A role cannot do what it is not allowed to | `test_permissions` (the complete role matrix) | `test_the_other_roles_cannot_list_the_staff_accounts` | Receptionist and doctor cannot open the staff accounts, even with the address |
| Passwords and sessions are protected | `test_passwords`, `test_tokens`, `test_config`, `test_validation_errors` | `test_the_database_does_not_contain_the_token` | The JavaScript of the page cannot read the session |

Manual review ([#14](https://github.com/IbaiZJ/Algebra-Applied-DevOps/issues/14)): keyboard use, visible focus, error messages, 200% zoom and wording. All the points passed.

### Stories that are not implemented yet

The tests are written together with each story. The IDs are the tasks of the [task decomposition](planning/06-Task-decomposition.md).

| User story | Unit | Integration | Browser | Manual |
|------------|------|-------------|---------|--------|
| US-02 Register a doctor | No: only required fields (1) | T-02.4 | T-02.5 | T-02.6 |
| US-03 Register a patient | No (1) | T-03.4 | T-03.4 | No: the same fields are reviewed in T-08.5 |
| US-04 Schedule an appointment | T-04.4: conflicts and limits of the time slots | T-04.4: two bookings at the same time | T-04.5 | T-04.6 |
| US-05 Record a visit | No (1) | T-05.4 | T-05.5 | T-05.6 |
| US-06 List and filter appointments | No (1) | T-06.3 | T-06.4 | T-06.5 |
| US-07 Search for a patient | No (1) | T-07.3 | T-07.4 | T-07.5 |
| US-08 Edit a patient | No (1) | T-08.3 | T-08.4 | T-08.5 |
| US-09 Change or cancel an appointment | T-09.2: conflicts | T-09.2 | (2) | (2) |
| US-10 to US-20 | (2) | T-10.2 to T-20.2 | (2) | (2) |

1. The result depends on the database or on the validation of the API, so an integration test checks it better than a unit test with a fake database.
2. These stories only have a first version of their tasks. The other levels are decided when the story is refined, before its sprint.

There is only one API journey because the browser tests already go through the web interface, the API and the database. The journey adds the case of using the deployed API directly.

## Pipeline

The workflow [ci.yml](../.github/workflows/ci.yml) runs on every pull request and on `main`:

```mermaid
flowchart LR
    unit[backend checks + unit tests] --> integration[backend integration tests]
    integration --> containers[container build + browser tests]
    frontend[frontend checks] --> containers
    containers -->|only main| publish[publish dev images]
    publish --> deploy[deploy and verify]
```

- **Fast checks first.** The first jobs (format, lint, types and unit tests) take about 15 seconds. The containers are only built if they pass.
- **The tested images are the published ones.** The browser tests use the containers, and the same images are published after them. If a test fails, nothing is published. A `v*` tag does not build or test again: it gives a new name to an image that already passed (see [publishing.md](publishing.md)).
- **The last job is a rehearsal.** It deploys the published images over the last release in a temporary environment, and fails if any request fails (see [deployment.md](deployment.md#pipeline)).
- **Results are kept as artifacts**, also when a test fails: JUnit files for the backend, and the Playwright report with a screenshot and a trace of each failure.
- **No automatic retries.** A test that only passes sometimes has to be corrected.

The four jobs that run in a pull request are required checks in the ruleset of `main`, so a pull request with a failed test cannot be merged.

## Quality gate

At least **90%** of the lines of `passwords`, `tokens`, `config`, `authentication`, `permissions` and `access` must be executed by the unit tests. At the moment it is 96%.

- **Why only these modules:** they decide who can enter and what each role can do, so a mistake there exposes patient data. The routes and the database code are left out because the integration tests check them with a real PostgreSQL. A single percentage for everything could hide an untested security rule behind simple code.
- **Why 90% and not 80%:** these modules are small and do not need a database, so testing them is cheap.
- **Why not 100%:** the missing lines only connect the rules with the framework, and the integration tests execute them.

Coverage does not show whether the results are checked. That is why `test_permissions` also contains the complete role matrix of the [requirements](planning/03-Roles-and-access-control.md), and fails if a role gains or loses a permission.

## A failed and corrected pipeline

In pull request [#134](https://github.com/IbaiZJ/Algebra-Applied-DevOps/pull/134) I changed `httpOnly: true` to `httpOnly: false` in the session cookie on purpose. The application works exactly the same for the user, but any script on the page could read the session and steal it.

| Run | Commit | Result |
|-----|--------|--------|
| [#11](https://github.com/IbaiZJ/Algebra-Applied-DevOps/actions/runs/52015441674) | With the change | Failed in `container build + browser tests`; the other three jobs passed |
| [#12](https://github.com/IbaiZJ/Algebra-Applied-DevOps/actions/runs/52015755414) | Change reverted | Success |

The failing test was `the JavaScript of the page cannot read the session`. No other level could find the problem: the cookie is created by the web server, and the backend tests never use it.
