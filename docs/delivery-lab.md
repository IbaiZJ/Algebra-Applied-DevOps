# Lab 9 report: deployment strategies

| Repository | What it contains |
|------------|------------------|
| [deploy-demo](https://github.com/IbaiZJ/deploy-demo) | The five strategies with a small demo application, and its pipeline |
| This repository | The deployment of the hospital application, described in [deployment.md](deployment.md) |

## Task 0: Preparation

The same code gives the four images, and only the build arguments change: `1.0.0`, `2.0.0`, `2.1.0-broken` (its health check never succeeds) and `2.2.0-flaky` (healthy, but half of its requests fail). `probe.sh` acts as the users. With the flaky image it received 16 correct answers and 14 errors.

I changed some things in the scripts of the instructions:

- **`probe.sh` measures the interruptions with a clock.** Counting the failed requests is not enough on Windows, because a request without an answer can take up to 2 seconds.
- **`canary-rollout.sh` stopped without a message when the log was empty.** `grep` found nothing, and `set -e` ended the script. The pipeline would have accepted it as a canary that was stopped correctly.
- **`rolling.sh` waits until the router answers.** I found this problem in the pipeline (Task 6).
- **`rolling.sh` can replace several instances at a time,** with the variable `SURGE`.

## Task 1: Regular deployment

Version `2.0.0` was deployed first in `test`. At that moment `test` answered `2.0.0` and `prod` still answered `1.0.0`. Then it was promoted to `prod`.

| Deployment in `prod` | Time without service |
|----------------------|----------------------|
| `1.0.0` to `2.0.0` | 2.0 s |
| `2.0.0` to `1.0.0`, with `READY_DELAY=5` | 2.0 s |
| `1.0.0` to `2.1.0-broken` | 2.2 s |
| Automatic rollback to `1.0.0` | 2.1 s |

`READY_DELAY` did not change the result, because the demo application answers the users although it says that it is not ready. A real application could not do it. The hospital application needs 14.2 s, because it has to update the database and start the API and the web in order.

The broken version, seen by the users:

```text
1.0.0  →  no answer  →  2.1.0 (82 requests)  →  no answer  →  1.0.0
```

```text
[prod] deploying 2.1.0-broken (currently: 1.0.0)
[prod] verification FAILED for 2.1.0-broken
[prod] rolling back to 1.0.0
```

### Questions

1. **Where does the downtime come from?** There is only one copy and one port, so the old container has to stop before the new one starts. The time has two parts: stopping and creating the containers, and the start-up of the application. In the demo almost everything is the first part. In the hospital application the update of the database and the start-up of the API and the web are added, and the total was 14.2 s.
2. **Why a health check and a smoke test?** The health check says that the process is ready. The smoke test checks that real requests work. Neither finds an error that appears sometimes: the smoke test makes 10 requests, so a version that fails 1% of the time passes it 90% of the time. It happened in this project: the sign-in of `0.2.0` failed only when the database was slow, and all the checks passed.
3. **How long did the rollback take?** The script waited about 30 seconds before it decided that the version was bad, and the broken version was serving the users during that time. Then the rollback caused another 2.1 s without service. It is a risky strategy, because the new version is checked when the users already have it, and going back is another interruption.
4. **When is it the right choice?** For an internal tool that can stop at night, and for a test environment. Also when two versions cannot run at the same time, for example because of a change in the database that is not compatible.

## Task 2: Blue-green deployment

One probe was running during a deployment, a rollback and a second switch. All the 342 requests had a correct answer:

```text
 32 × 1.0.0   →   244 × 2.0.0   →   18 × 1.0.0   →   48 × 2.0.0
        deployment          rollback         switch again
--- interruptions: 0 ---
```

After the rollback, the same container as before answered (`7079ecea25c2`), because it had never stopped.

| Release | Result |
|---------|--------|
| `2.1.0-broken` | Refused. The users stayed in `2.0.0` and no request failed |
| `2.3.0-flaky5`, which fails 5% of the time | **Accepted** in the first attempt. 64 requests received it before I went back, and 1 of them was an error |

The smoke test makes 10 requests, so a version like this one passes 60% of the time (0.95¹⁰). The rollback was fast, but somebody had to notice the error and decide.

### Questions

1. **What does it cost and what does it buy?** It needs two copies of the application, a router, and versions that can share the database. It gives deployments without interruptions, a check before the users arrive, and a fast rollback.
2. **Why is the rollback instant, and until when?** Because the old version is still running and only the router changes. It is available until the next deployment, which uses the old environment for the new version. It can be reused when the new version has worked for enough time, for example after one day of normal use.
3. **What happens to the requests in progress?** nginx starts new workers with the new configuration. The old workers do not accept new connections, but they finish the requests that they already have. That is why none failed.
4. **What problems do the database and the sessions cause?** The two versions use the same database, so a migration cannot break the old one. With expand/contract, the new structure is added first and the old one is deleted some releases later. A session kept in the memory of one environment would be lost in the switch. In the hospital application the sessions are in the database, and I was still signed in after the switch.
5. **Why is the idle environment tested through its own port?** Because the router still sends everything to the old version. A test through the router would check the version that the users already have.

## Task 3: Canary deployment

The share of the traffic for the new version:

| Requests | Configured | Received by the canary |
|----------|-----------|------------------------|
| 300 | 10% | 28 (9.3%) |
| 300 | 50% | 137 (45.7%) |
| 30, five times | 10% | 2, 2, 1, 1 and 5 |

The good version went from 5% to 25%, 50% and 100% without errors, and it was promoted: 1,600 requests, 722 of them in the canary. The flaky version was stopped in the first step:

```text
1) deploying the canary 2.2.0-flaky with 0 % of the traffic
2) the canary receives 5 % of the traffic
   canary error rate: 56.5 %   (limit: 2 %)
!! the canary is not healthy: ROLLING BACK (all the traffic to stable)

stable  requests=377   errors=0    error_rate=0.0%
canary  requests=23    errors=13   error_rate=56.5%
```

### Questions

1. **How many users were affected?** 23 of 400 requests reached the bad version (5.8%), and 13 failed (3.3%). In a regular or a blue-green deployment all the requests would have received it, and about 200 of 400 would have failed.
2. **Why are decisions on 20 requests unreliable?** With so few, the result depends on luck. In the test with 30 requests, the canary received between 1 and 5. With 20 requests and a limit of 2%, only one error is already 5% and stops a good version, and a version that fails 1% of the time will probably show no errors. The solution is to wait until the canary has a minimum number of requests, for example 500, instead of a fixed total, and to compare it with the stable version.
3. **When is a split per request a problem?** When the two versions look different or keep data in a different way: the same user could see one screen and then the other. The split can use something that does not change, such as a cookie or the address of the client, in `split_clients`.
4. **Which other metrics?** The response time, especially of the slowest requests, the use of memory and CPU, the restarts of the containers, and results of the business, such as the number of appointments created.
5. **What is the difference with rolling?** In a canary, the router decides the percentage, and it grows only if the measurements are good. In a rolling deployment, the percentage depends on how many instances have been replaced, and it grows if the instances are healthy.

## Task 4: Rolling deployment

Four instances, with the probe running. No request was left without an answer in any of the rollouts.

| Rollout | Result | Time |
|---------|--------|------|
| `2.0.0` | Four instances replaced. The two versions answered at the same time during the rollout | 39 s |
| `2.1.0-broken` | Stopped in the first instance. The four old instances continued, without errors | 26 s |
| `2.2.0-flaky` | **Not stopped**: four instances replaced | 40 s |
| Rollback to `1.0.0` | Another complete rollout | 32 s |
| `2.0.0`, two at a time | Two steps instead of four | 18 s |

The flaky version and its rollback caused 45 errors.

```text
!! app-6d56 did not become healthy: the rollout is STOPPED. The remaining old instances keep serving.
```

### Questions

1. **`maxSurge` and `maxUnavailable`:**

   | Surge / unavailable | Speed | Capacity during the rollout | Resources |
   |---------------------|-------|-----------------------------|-----------|
   | 1 / 0 | Slow, one by one | Always 100% | One extra instance |
   | 0 / 1 | Slow, one by one | 75% with four instances | Nothing extra |
   | 2 / 1 | Fast | At least 75% | Two extra instances |

   I added `SURGE=2` to the script. It took 18 s instead of 39 s. It needs space for two more instances, and a version with an error reaches half of the users in the first step instead of a quarter.
2. **Why does it have to be backward compatible?** Because the two versions work at the same time, with the same database and the same users. In a regular deployment the old version has stopped before the new one starts.
3. **Why `docker stop -t 10` and `SIGTERM`?** `SIGTERM` asks the application to stop. It finishes its requests and does not accept new ones. If it has not finished after 10 seconds, Docker kills it. Killing it directly would cut the requests in progress. The exec form of `CMD` is necessary because with the shell form the signal arrives at the shell, and not at the application.
4. **Why did the flaky rollout succeed?** Because the script only looks at the health check, and this version says that it is healthy. I would measure the error rate after each instance and stop above a limit, as in the canary.
5. **When would I prefer rolling to blue-green?** With many instances, because duplicating all of them is expensive. Also in Kubernetes, where it is the default strategy.

## Task 5: A/B testing

**The same user, the same variant.** A user with the cookie received the variant A in six visits. Five new users received A, A, B, A and B. With the cookie `ab=b`, the answer was B.

**The experiment,** with 1,500 users. In the simulation, 10% of the users of A buy and 14% of the users of B:

```text
variant A: visitors=755   conversions=69   rate=9.14%
variant B: visitors=745   conversions=87   rate=11.68%
difference (B - A) = +2.54 points, z = 1.61  ->  not significant
```

With this result I would not choose any variant yet. B is really better, but 1,500 users were not enough to show it. "Not significant" means that there is not enough data, and not that the variants are equal.

**Two equal variants,** five times: z = 0.26, 0.66, 0.28, -1.35 and -1.38. There was no false alarm. With a 95% level, one of every 20 experiments is expected to give one.

**Looking at the result every 200 users:**

| Users | 200 | 400 | 600 | 800 | 1,000 | 1,200 | 1,400 | 1,600 | 1,800 | 2,000 |
|-------|-----|-----|-----|-----|-------|-------|-------|-------|-------|-------|
| z | 0.26 | 1.46 | 1.56 | 1.48 | **2.01** | 1.46 | **2.25** | 1.92 | 1.60 | 1.84 |

It was significant with 1,000 and with 1,400 users, and not at the end. If I stop the first time that it says "significant", I can choose a variant by luck. The number of users has to be decided before the experiment.

**Only 10% of the users for B:** 1,356 users in A and 144 in B, with z = 2.92. It was significant, but the rate measured for B was 16.0% when the real one is 14%. With so few users the result is not precise.

### Questions

1. **Why must the assignment be sticky?** Without the cookie, one user could see A and then buy in B, so the purchase would count for the wrong variant. The difference between the variants would disappear, and the user would see the page change.
2. **What is the difference with a canary?** A canary asks if the new version works. It looks at errors, it lasts minutes or hours, and it ends with the new version for everybody or with a rollback. An A/B test asks which version is better for the business. It looks at conversions, it lasts days or weeks, and both versions work correctly. The same router can do both, because both divide the traffic.
3. **Why at the same time?** Because other things change from one week to another, such as holidays, prices or advertising. If the variants run together, these changes affect both in the same way.
4. **Which ethical questions are there?** If the users know that they are part of an experiment, which data is kept and for how long, and if one variant can harm somebody. In a hospital I would not do experiments with anything that affects the care of a patient.
5. **What does "statistically significant" mean?** That a difference like this one would be rare if the two variants were equal. It does not mean that the difference is large or important, or that it is certain.

## Task 6: The pipeline

[cd.yml](https://github.com/IbaiZJ/deploy-demo/blob/main/.github/workflows/cd.yml) runs three strategies, each one in an empty machine. I also made the check of the canary stricter: it has to stop because of its error rate, and not for any other reason.

| Run | Result |
|-----|--------|
| [First run](https://github.com/IbaiZJ/deploy-demo/actions/runs/52979625787) | `rolling` failed |
| [After the correction](https://github.com/IbaiZJ/deploy-demo/actions/runs/52980212556) | The three jobs passed |
| [Broken on purpose](https://github.com/IbaiZJ/deploy-demo/actions/runs/52980492452), in [this pull request](https://github.com/IbaiZJ/deploy-demo/pull/1) | `blue-green` failed, as expected |

**The first failure was a real one.** The same script worked on my computer. In GitHub, the first of 356 requests had no answer, because `docker run` returns before nginx is listening. GitHub's machine is probably faster than mine, so the first user arrived too early. The correction waits for the router.

**The failure on purpose.** I removed the health check and the smoke test of blue-green, and deployed the broken version:

```text
requests=59  failed=0
FAILED: the final version is not 2.0.0
```

No request failed, so only the check of the final version found the problem.

### Questions

1. **What does an ephemeral environment give, and what not?** It is always clean and equal, it costs nothing when it is not used, and it tests the deployment itself. It does not show how the version works with real data, with many users, with several servers or with the real network and its certificates.
2. **Why are these checks better than "the script exited with 0"?** Because they look at what the users received. In the first run the deployment script finished correctly and one request had failed. In the original canary script, an error of the script looked the same as a canary that was stopped correctly.
3. **Which strategy would I not put there?** A/B testing. It needs real users and days of data. With simulated users the pipeline would only check the numbers that I chose. What can be tested there is the cookie.

## Task 7: The hospital application

The environments, the choice of the strategies, the evidence and the rollback procedure are in [deployment.md](deployment.md).

| Part | Issue | Pull request |
|------|-------|--------------|
| Deployment scripts for `test` and `prod` | [#149](https://github.com/IbaiZJ/Algebra-Applied-DevOps/issues/149) | [#150](https://github.com/IbaiZJ/Algebra-Applied-DevOps/pull/150) |
| Job `deploy and verify` in the pipeline | [#151](https://github.com/IbaiZJ/Algebra-Applied-DevOps/issues/151) | [#152](https://github.com/IbaiZJ/Algebra-Applied-DevOps/pull/152) |

## Comparison

All the values are my own measurements with the demo application, except the ones marked as estimated.

| | Regular | Blue-green | Canary | Rolling | A/B testing |
|---|---------|------------|--------|---------|-------------|
| Time without service | 2.0 s | 0 | 0 | 0 | 0 |
| Requests lost in a good deployment | 2 | 0 of 342 | 0 of 1,600 | 0 of 104 | Not measured |
| Version that is never healthy | 82 requests received it | 0 | Not tested | 0 | Not applicable |
| Version that fails sometimes | All the users (estimated) | All the users: 64 requests, 1 error (5% of failures) | 23 of 400 requests, 13 errors (50% of failures) | More users in each step: 45 errors (50% of failures) | Not applicable |
| Rollback | About 30 s to detect it, and 2.1 s without service | One command, without interruption | Automatic, in the first step | 32 s, without interruption | Change the share of the traffic |
| Resources | 1 copy | 2 copies | 2 copies, and measurements | 1 extra instance | 2 variants |

I would use the **regular** deployment for test environments and for internal tools that can stop at night. **Blue-green** is good for a small application that cannot stop, such as the hospital one. **Rolling** is better with many instances, and **canary** for applications with a lot of traffic and good monitoring, where an error for all the users would be expensive. **A/B testing** is not an alternative to the others: it is used after the version works, to decide which design is better.
