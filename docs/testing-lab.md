# Lab 7 report: automated testing and the CI/CD pipeline

I followed the Java track. The sample application, LendIt, and its tests are in [testing-demo](https://github.com/IbaiZJ/testing-demo). Java and Maven run inside the `maven:3-eclipse-temurin-21` container, because they are not installed on my computer.

## Task 1: Unit tests

There are 21 unit tests: 8 for `LateFeeCalculator` and 13 for `LoanService`. They use fake repositories (Mockito) and a clock fixed on 15 January 2026, so they need no server and give the same result on any day.

Most of them check the limits of the rules, where mistakes are more likely:

| Rule | Just inside | Just outside |
|------|-------------|--------------|
| No fee during the first 14 days | 14 days: 0.00 | 15 days: 0.50 |
| The fee is never higher than 10.00 | 33 days: 9.50 | 34 days: 10.00 |
| At most 3 active loans | 2 loans: accepted | 3 loans: rejected |

### Coverage

The tests execute all the lines (39 of 39) and all the branches (14 of 14) of the `domain` package. The quality gate requires 80% of the lines.

![JaCoCo coverage report of the domain package](images/lab7-coverage.png)

By instructions the coverage is 97%. What is missing is the error for a loan whose item no longer exists. It shares a line with code that is executed, so the line counts as covered although that case is not tested.

### A bug on purpose

I changed `>= MAX_ACTIVE_LOANS` to `> MAX_ACTIVE_LOANS`, which allows a fourth loan. One test failed:

```text
[ERROR] LoanServiceTest.lend_rejectsAFourthActiveLoan
[ERROR] Tests run: 21, Failures: 1, Errors: 0, Skipped: 0
[ERROR] BUILD FAILURE
```

Without that test the bug would have gone unnoticed, and the line would still count as covered, because other tests execute it. Coverage shows which code is executed, not whether the result is checked. That is why the limits of each rule need their own tests.

### Questions

**Why does `Assert.Equal` on `decimal` in C# not have the problem of `BigDecimal`?**
In Java, `equals()` also compares the scale, so `0.0` and `0` are different, and the test has to use `isEqualByComparingTo`. In C#, two `decimal` values are equal when their numeric value is the same.

**Why are Mockito's strict stubs useful?**
They make a test fail when it prepares an answer that the code never asks for. That usually means that the test does not check what its author believed, or that the code has changed and the test has not.

## Task 2: Integration tests

There are 10 integration tests. They start the whole Spring application on a free port and call it with real HTTP requests. `LateFeeApiTest` replaces the clock with one that the test can move forward, so it can check the fee after 20 days without waiting.

![Result of the integration tests](images/lab7-integration.png)

### Questions

**1. Two bugs that these tests can find and the unit tests cannot**
A wrong route, for example `/loan` instead of `/loans`, and a rule violation that returns `500` instead of `409` because its exception is not handled. The unit tests call the Java methods directly, so they never use the routes, the JSON or the error handling.

**2. Why does every test create its own item and use its own borrower name?**
All the tests share the same running application and its data. If two of them used the borrower `ana`, the loans of one would count towards the limit of the other. A test could then pass alone and fail together with the rest, or depend on the order in which they run.

**3. Why is an integration test slower than a unit test?**
Because of the start: Spring has to create all its components and open a web server before the first test. After that, each HTTP request takes little time.

## Task 3: End-to-end tests

The application runs in a container started from its Docker image, and the tests only know its address (`BASE_URL`). There are three journeys:

1. A borrower lends an item, nobody else can lend it, and the borrower returns it.
2. A borrower with three loans is refused the fourth one, returns an item and then gets it.
3. A blank item name and a blank borrower are rejected, and the list of items does not change.

```text
[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

### Breaking it on purpose

| Problem | Result of the E2E tests | Would unit and integration tests find it? |
|---------|-------------------------|-------------------------------------------|
| Wrong port mapping (`-p 9090:8080`) | 3 errors, `java.net.ConnectException` | No. The application is correct; only its address is wrong. |
| Broken image (`ENTRYPOINT` with a `.jar` that does not exist) | 3 errors, `java.net.ConnectException` | No. They run the code directly and never use the image. |

The two problems give the same error, because in both cases nobody answers on port 8080. To tell them apart you have to look at the container: with the wrong port it is running, and with the broken image it has stopped and `docker logs` says `Unable to access jarfile wrong.jar`.

### Questions

**1. What can an E2E test detect that an integration test cannot?**
Problems of the packaging and the environment: a wrong `Dockerfile`, a missing file, a port that is not published or a wrong configuration. The integration tests start the application inside the test process, so they do not go through any of that.

**2. Why do the E2E tests make up unique names?**
The container keeps its data between runs. With a fixed borrower, the second run of the suite against the same container would find the loans of the first one, and the limit of three would be reached too soon.

**3. What makes an E2E test slower and more fragile?**
The image has to be built and the container started before the first test, and every step goes through the network. It can also fail for reasons that are not in the code, such as a port in use or a container that is still starting.

## Task 4: Automated UI tests

Four tests drive a real Chromium browser with Playwright:

1. A new item appears in the list.
2. Lending an item changes its status to `Lent out` and disables its button.
3. A blank borrower is rejected with an error, and the item stays available.
4. An item lent by one user cannot be lent from another browser.

```text
[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0
[INFO] BUILD SUCCESS
```

Screenshot taken by the second test:

![LendIt page after lending an item](images/lab7-ui.png)

The class `LendingPage` is a page object: it contains the locators and actions of the page, so a change in the page is corrected in one place.

The first test of the lab instructions did not work as written. `getByText(name)` found two elements, the message `Added ...` and the item in the list, and Playwright fails when a locator is ambiguous. I limited the search to the list.

### Questions

**1. Why is the item created through the API and not by clicking?**
The test checks how an item is lent, not how it is created. Preparing the data through the API is faster, and a problem in the creation form does not make this test fail.

**2. What is wrong with `Thread.sleep(3000)` before an assertion?**
It always waits three seconds, even when the page is ready after 50 ms, and it still fails if the page needs four. Playwright repeats the check until it is true or a time limit is reached, so it waits only as long as necessary.

**3. Which UI tests could be replaced by a lower-level test?**
The rule behind the third test, that a blank borrower is rejected, is already checked by the unit and integration tests. The UI test only adds that the message is shown. The others could not be replaced, because they check code that exists only in the page: the list, the text `Lent out` and the disabled button.

## Task 5: The CI/CD pipeline

The workflow [java-ci.yml](https://github.com/IbaiZJ/testing-demo/blob/main/.github/workflows/java-ci.yml) runs on every pull request, on `main` and on `v*` tags. It has three jobs, from the fastest to the slowest:

```text
build + unit tests  ->  integration tests  ->  image + E2E + UI tests  ->  push (only main and v* tags)
```

I changed three things from the instructions:

- There is no `paths` filter. The three jobs are required checks, so a pull request that only changed the README would wait forever for jobs that never start.
- The jobs use `ubuntu-24.04` instead of `ubuntu-latest`, so that a change of the runner does not break the installation of the browser.
- `curl` uses `--retry-all-errors`, because Docker accepts the connection before the application is ready and then resets it.

### Runs

| Run | Event | Result |
|-----|-------|--------|
| [#1](https://github.com/IbaiZJ/testing-demo/actions/runs/51960441765) | Pull request #6, the pipeline itself | Success |
| [#2](https://github.com/IbaiZJ/testing-demo/actions/runs/51960899887) | Merge into `main` | Success, image published |
| [#3](https://github.com/IbaiZJ/testing-demo/actions/runs/51961684418) | Pull request #7 with a bug in the loan limit | Failed in the unit tests, after 18 s |
| [#4](https://github.com/IbaiZJ/testing-demo/actions/runs/51961819285) | Pull request #7, corrected | Success |
| [#5](https://github.com/IbaiZJ/testing-demo/actions/runs/51961844896) | Pull request #8 with a changed text in the page | Failed in the UI tests, after 3 min 18 s |
| [#6](https://github.com/IbaiZJ/testing-demo/actions/runs/51962421770) | Pull request #8, corrected | Success |
| [#7](https://github.com/IbaiZJ/testing-demo/actions/runs/51962526686) | Merge of #7 into `main` | All tests passed, but the image could not be pushed |
| [#8](https://github.com/IbaiZJ/testing-demo/actions/runs/51962771387) | Merge of #8 into `main` | Success, image published |
| [#9](https://github.com/IbaiZJ/testing-demo/actions/runs/51962881358) | Tag `v0.2.0` | Success, image published as `0.2.0` |

Published images: [lendit-java](https://github.com/IbaiZJ/testing-demo/pkgs/container/testing-demo%2Flendit-java).

### A pull request that breaks a unit test

Changing `>=` to `>` in the loan limit made the first job fail. The other two were skipped, and GitHub blocked the merge:

![Pull request blocked by a failing unit test](images/lab7-blocked-unit.png)

### A pull request that breaks only the page

Changing the text `Lent out` to `On loan` in `index.html` turned only the third job red:

![Only the third job fails](images/lab7-blocked-ui.png)

The unit and integration tests did not find it because they never open the page. The rules and the API still worked; only what the user sees had changed.

### A failure that was not in the code

In run #7 all the tests passed, but `docker push` failed with `unknown blob`, an error of the registry. The next run pushed the image without any change in the workflow, so it was a temporary problem. I read the log before running anything again: if the cause had been an unstable test, repeating it would only have hidden the problem. Retrying the push automatically would avoid this failure.

### Questions

**1. Why do `integration` and `e2e` declare `needs:`?**
Without it, the three jobs would start at the same time. With it, each one waits for the previous one to pass. When the unit tests fail, the run ends in 18 seconds instead of more than 3 minutes.

**2. Why is the image built with `load: true` and pushed in a later step?**
`load: true` leaves the image in the runner, so the E2E and UI tests can use it. It is pushed only after they pass. With `push: true`, the image would already be published before being tested.

**3. Why is the push guarded by `github.event_name != 'pull_request'`, and why do the tests still run on pull requests?**
A pull request contains changes that nobody has accepted yet, so they must not be published. The tests have to run precisely then, because their purpose is to decide whether the change can be merged.

**4. What are the `concurrency` settings good for?**
When a new commit is pushed to a pull request, the run of the previous commit is cancelled, because its result no longer matters. On `main` nothing is cancelled, so every merge is completely tested.

**5. How do the git tag `v0.2.0` and the image tag `0.2.0` relate?**
Pushing the git tag starts the workflow, which removes the `v` and uses the rest as the image tag. In this workflow the image is built again for the tag, so its digest is different from the one published from `main`, although the code is the same.

**6. Why are the results uploaded with `if: always()`?**
By default, the steps after a failure are skipped. The reports are most useful when a test fails, so they have to be uploaded in that case too.

**7. How does `curl --retry` prevent a flaky pipeline?**
The application needs a few seconds to start. `curl` asks repeatedly until it answers, and only then do the tests begin. Without it, the tests would sometimes start too early and fail, depending on the speed of the runner.

## Task 6: my own project

The test plan, the pipeline and the quality gate of the hospital application are in [testing.md](testing.md).
