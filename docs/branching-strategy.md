# Branching strategy

## 1. Chosen strategy

The project uses **feature branching**: `main` is the only permanent branch, and every issue gets a short-lived branch that returns to `main` through a pull request.

| Criterion | Situation in this project | Consequence |
|-----------|---------------------------|-------------|
| Team size | One student covers all roles. | There is nobody to coordinate through a `develop` branch, and forks would add work without protecting anything. |
| Release frequency | Four two-week sprints, with one release at the end of each. Only the latest version is maintained. | A tag on `main` is enough. Git Flow's `develop` and `release/*` branches would only mean merging every fix twice. |
| Test maturity | There are no automated tests or CI yet; both are planned from Sprint 1. | Trunk-based development needs strong tests on every commit. Until they exist, a pull request is the point where a change is checked. |
| Planned CI/CD | GitHub Actions will run on pull requests, publish an image from `main` and version releases with tags. | One pull request per issue and one permanent branch match these three triggers directly. |
| Parallel features | Normally one or two branches are open at a time. | The conflict risk is low, provided that branches stay short. |

**Alternatives considered.** Trunk-based development is the closest alternative, and is worth reconsidering once the test suite is reliable. Git Flow suits products that support several versions at once. Forking suits external contributors without write access. Neither applies here.

**Accepted cost.** A branch that stays open too long drifts away from `main`. To limit this, a branch covers one task or one small story and should be merged within a few days.

## 2. Branch types and naming

| Branch | Lifetime | Created from | Purpose |
|--------|----------|--------------|---------|
| `main` | Permanent | - | Finished work that can be released at any time |
| `<issue-number>-<id>-<short-description>` | Days | `main` | One task, small story, bug or chore, e.g. `18-t-03-2-patient-form` |
| `hotfix/<version>` | Hours | `main` | Urgent fix of a released version, e.g. `hotfix/1.0.1` |

The full naming rules are in [git-workflow.md](git-workflow.md#branch-naming-convention).

## 3. Merge rules

- **Protection:** `main` is protected. Changes need a pull request, and force pushes and deletion are blocked.
- **Reviewer:** this is a one-person project, so I review my own pull requests. No approval is required on GitHub, because an author cannot approve their own pull request.
- **Merge method:** squash and merge. Each issue becomes one commit on `main`, titled with the pull request title in Conventional Commit style. This keeps the history readable and lets a whole change be reverted at once. The individual commits remain visible in the pull request.
- **After merging:** the branch is deleted.

Before merging, I read the full diff on GitHub and check that:

1. the change meets the acceptance criteria and contains nothing unrelated to the issue;
2. there are no secrets or real patient data;
3. tests cover the changed behaviour, especially permissions, or the pull request explains how it was checked manually;
4. affected documentation is updated;
5. the branch has no conflicts with `main`.

Once the CI workflow exists (T-E6.2), its checks will also be required by the protection rule.

## 4. Release rules

- **Numbering:** semantic versioning, `vMAJOR.MINOR.PATCH`. Each finished increment raises `MINOR`, and a hotfix raises `PATCH`. An increment is one or more complete user stories that are useful by themselves, so a sprint can deliver more than one version.
- **Plan:** `v0.1.0` marks the containerized starting point, and `v0.2.0` delivers the access by role (US-01). `v1.0.0` follows after Sprint 4, when the product is complete.
- **Where:** annotated tags, created only on commits that are already on `main`.
- **Who and when:** I first create a release candidate (`-rc.1`). When I have reviewed it and accepted the increment, I create the release tag on the same commit.

```bash
git switch main && git pull
git tag -a v0.2.0-rc.1 -m "Release candidate 0.2.0"
git push origin v0.2.0-rc.1
# after the review, the same commit becomes the release
git tag -a v0.2.0 "v0.2.0-rc.1^{commit}" -m "Access by role"
git push origin v0.2.0
```

What the tags publish is in [publishing.md](publishing.md).

A hotfix follows the same path as any other change: branch, pull request into `main`, then a new `PATCH` tag. A published tag is never moved; a wrong release is corrected with a new version.

## 5. Conflict policy

- **Who:** the author of the pull request that is merged later resolves the conflict, on their own branch and never on `main`.
- **How:** rebase onto the current `main`, resolve, run the available checks again and update the branch:

```bash
git fetch origin
git rebase origin/main
# resolve the files, git add <file>, git rebase --continue
git push --force-with-lease
```

- **In case of doubt:** run `git rebase --abort`, then read the issue and pull request behind the other change. If both changes cannot be kept, the acceptance criteria decide, and the reason is written in the pull request.
- **Not allowed:** taking one whole side (`--ours` or `--theirs`) without reading what is discarded.
- **Prevention:** keep branches small, rebase before opening the pull request, and do not mix reformatting with other changes.

## 6. Diagram

```text
                                               v0.1.0       v1.0.0     v1.0.1
                                               |            |          |
main    o------------------S1------------------S2---- ... --o----------H1-->
         \                 : \                 :             \         :
          a---b---c........   d---e............               h........
          12-t-01-2-...       14-t-02-1-...               hotfix/1.0.1
```

- `a`, `b`, `c`, `d`, `e` and `h` are commits on short-lived branches. The issue numbers are illustrative.
- `S1`, `S2` and `H1` are the squash commits that each pull request adds to `main`. The dotted lines show which branch they come from: after a squash, Git does not record a merge link.
- Tags exist only on `main`.
