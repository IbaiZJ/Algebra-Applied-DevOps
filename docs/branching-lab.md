# Lab 5 report: branching strategies

The strategies were practised in separate repositories with mock commits. The strategy chosen for this project is described in [branching-strategy.md](branching-strategy.md).

## Task 1: Trunk-based development

Repository: [branching-trunk-demo](https://github.com/IbaiZJ/branching-trunk-demo). The two developers, Anna and Marko, were simulated with two branches in one clone.

### Commit graph

```text
* e2a6ea3 (HEAD -> release/0.1, tag: v0.1.1, origin/release/0.1) Fix search crash
| * d5fa257 (origin/main, origin/HEAD, main) Fix search crash
|/
* 3092b5f (tag: v0.1.0) Turn dark mode to beta (#3)
| * 19a23ae (origin/tbd/marko-dark-mode, tbd/marko-dark-mode) Turn dark mode to beta
|/
* 5d4754f Turn dark mode on (#2)
| * 5ec6d98 (origin/tbd/anna-dark-mode, tbd/anna-dark-mode) Turn dark mode on
|/
* d54ee10 Enable new-checkout flag
* 0e69526 Add new checkout skeleton, flag is OFF (#1)
* e2d0ca5 Add search to feature list
* 503def3 Add feature list and flags (mock)
* a3d614d Initial commit
```

`main` is almost a straight line. The short branches `tbd/anna-dark-mode` and `tbd/marko-dark-mode` each contain one commit, and reached `main` as squash commits.

### Conflict during a rebase

Both branches changed the same line of `flags.txt`: Anna set `dark-mode=on` and Marko set `dark-mode=beta`. Anna's pull request was merged first, so `git rebase origin/main` stopped on Marko's branch with a conflict:

- `HEAD` ("ours") was Anna's value, because a rebase replays commits on top of the target branch.
- The other side ("theirs") was Marko's own commit.

The final value is `dark-mode=beta`, because dark mode was not ready for every user. After editing the file, the steps were `git add flags.txt`, `git rebase --continue` and `git push --force-with-lease`. Forcing was needed because the rebase rewrote a commit that was already pushed, and it was safe because nobody else used that branch.

The conflict affected a single line. In trunk-based development, conflicts are rare and small because branches live for hours and differ very little from `main`.

### Feature flags

A feature flag allows unfinished code to be merged into `main` while it stays switched off. The new checkout was merged with `new-checkout=off` and enabled later with a one-line commit. This is safer than keeping it in a branch for two weeks: the code is integrated with everyone else's changes from the first day, and the feature can be switched off again with another one-line commit.

### Release and cherry-pick

`v0.1.0` was tagged on `main`, and `release/0.1` was created from that tag. The search bug was fixed on `main` first and then copied to the release branch with `git cherry-pick -x`, which records the original commit in the message. The copy has a different hash and is tagged `v0.1.1`.

The fix goes to `main` first so that it is also included in the next version. If it existed only on `release/0.1`, the bug would come back in the next release.

## Task 2: Feature branching

Repository: [branching-feature-demo](https://github.com/IbaiZJ/branching-feature-demo). `main` is protected, and each of the three issues has its own branch and pull request.

| Issue | Pull request | Conflict solved with | Merge method |
|-------|--------------|----------------------|--------------|
| #1 Register user | [#4](https://github.com/IbaiZJ/branching-feature-demo/pull/4) | No conflict | Merge commit |
| #2 Login user | [#5](https://github.com/IbaiZJ/branching-feature-demo/pull/5) | Method A: merge `main` into the branch | Squash and merge |
| #3 Item list | [#6](https://github.com/IbaiZJ/branching-feature-demo/pull/6) | Method B: rebase on `main` | Rebase and merge |

### Commit graph

```text
* 6f2a5dc (HEAD -> main, origin/main, origin/HEAD) Describe item list (#3)
* e3e72d5 Add item list route (#3)
| * d4f4501 (origin/3-item-list) Describe item list (#3)
| * 3f61388 Add item list route (#3)
|/
* b855f59 Login user (#5)
| *   6c7b033 (origin/2-login-user) Merge remote-tracking branch 'origin/main' into 2-login-user
| |\
| |/
|/|
* |   21ff682 Merge pull request #4 from IbaiZJ/1-register-user
|\ \
| * | 3f52a7a (origin/1-register-user) Add registration to changelog (#1)
| * | 45bf37c Add register route (#1)
|/ /
| * c0eda78 Add login to changelog (#2)
| * d4fb1eb Add login route (#2)
|/
* 5a59538 Add routes and changelog (mock)
```

### The conflict

The branches added lines at the same place in the same files. After the first pull request was merged, GitHub blocked the second one:

![Pull request blocked by conflicts in CHANGELOG.md and routes.md](images/lab5-pr-conflict.png)

All the new lines were kept, because the changes did not contradict each other.

### Method A and method B

| | A: `git merge origin/main` | B: `git rebase origin/main` |
|---|---|---|
| Graph | The branch keeps its two commits and gains a merge commit (`6c7b033`) | The two commits are recreated on top of `main` in a straight line |
| Hashes | The existing commits do not change | The commits get new hashes: `5b0293f` became `3f61388` |
| Push | Normal `git push` | `git push --force-with-lease` |
| Where the conflict is solved | Once, in the merge commit | In each commit that conflicts; here, only the first one |

Method A is safer when several people share the branch. Method B gives a history that is easier to read, but it should only be used on a branch that nobody else is using.

### Merge methods on GitHub

- **Merge commit (#4):** both commits of the branch are in `main`, plus the merge commit `21ff682`. The graph shows where the branch started and ended.
- **Squash and merge (#5):** `main` received one commit, `b855f59`. The merge commit created with method A did not reach `main`.
- **Rebase and merge (#6):** both commits are in `main` with new hashes and no merge commit.

For the hospital project I use squash and merge: each issue becomes one commit on `main`, which is easy to read and to revert.

## Task 3: Git Flow

Repository: [branching-gitflow-demo](https://github.com/IbaiZJ/branching-gitflow-demo). `main` contains only released versions, and `develop` contains the work for the next one.

### Commit graph

```text
*   c2797fd (HEAD -> develop, origin/develop) Merge branch 'hotfix/1.0.1' into develop
|\
* \   186c65a Merge branch 'release/1.0.0' into develop
|\ \
* \ \   8450ffb Merge feature/notifications
|\ \ \
| * | | add6605 Mock: notifications
|/ / /
| | | *   f87847d (tag: v1.0.1, origin/main, main) Hotfix 1.0.1
| | | |\
| | | |/
| | |/|
| | * | 38e2770 Hotfix: login crash, bump to 1.0.1
| | |/
| | *   d887d6b (tag: v1.0.0) Release 1.0.0
| | |\
| | |/
| |/|
| * | 508bfd9 Release fix: typo
| * | 364432d Bump version to 1.0.0
|/ /
* |   50d70d0 Merge feature/item-catalog
|\ \
| * | 86eecc3 Mock: item-catalog
|/ /
* |   5eb4abf Merge feature/user-accounts
|\ \
| |/
|/|
| * ef9a2e4 Mock: user-accounts
|/
* f359715 Initial commit
```

### Conflict 1: the release back into `develop`

While `release/1.0.0` was being prepared, `feature/notifications` was merged into `develop`. Both added a line at the same place in `CHANGELOG.md`, so merging the release into `develop` caused a conflict. Both lines were kept: first the typo fix, which was already released, and then the notifications, which belong to the next version.

### Conflict 2: the hotfix back into `develop`

`hotfix/1.0.1` was created from `main`, because it fixes the released version. Merging it into `develop` caused a conflict in the same place of `CHANGELOG.md`, and both lines were kept again.

`VERSION` did not conflict: only the hotfix had changed it, so Git silently set it to `1.0.1` on `develop`. That number was wrong, because `develop` already contains a new feature that is not in `1.0.1`. I changed it to `1.1.0-dev`: a new feature raises `MINOR`, and `-dev` shows that the version is not released yet. A merge without conflicts can still give a wrong result, so it has to be reviewed.

### Branches merged into both `main` and `develop`

`release/1.0.0` and `hotfix/1.0.1`. They go to `main` to be released, and to `develop` so that their fixes are also in the next version. If the hotfix had stayed only on `main`, version `1.1.0` would have brought the login crash back.

## Task 5: Merge conflicts in depth

Repository: [branching-conflict-lab](https://github.com/IbaiZJ/branching-conflict-lab).

### One conflict, several solutions

`branch-a` and `branch-b` change line 2 of `notes.txt` in different ways. `branch-a` also changes line 6, which does not conflict with anything. The same merge was solved in three copies of `branch-b`:

| Branch | Solution | Line 2 | Line 6 |
|--------|----------|--------|--------|
| `fix-manual` | Manual edit | `line 2 (A and B)` | `line 6 (A)` |
| `fix-ours` | `git checkout --ours -- notes.txt` | `line 2 (B)` | `line 6` (the change from A is lost) |
| `fix-x-ours` | `git merge -X ours branch-a` | `line 2 (B)` | `line 6 (A)` |

```text
*   f8131d4 (HEAD -> fix-x-ours, origin/fix-x-ours) Merge branch 'branch-a' into fix-x-ours
|\
| | * d7c22ca (origin/fix-ours, fix-ours) Merge branch 'branch-a' into fix-ours
| |/|
|/|/
| | * 0ebad9c (origin/fix-manual, fix-manual) Merge branch 'branch-a' into fix-manual
| |/|
|/|/
| * 7bee818 (origin/branch-a, branch-a) A changes lines 2 and 6
* | 8196624 (origin/branch-b, branch-b) B changes line 2
|/
* d9363a2 (origin/main, main) Add notes.txt
```

The three merges look the same in the graph, although their content is different. The graph shows that two branches were merged, not how the conflict was solved.

When to use each way:

- **Manual edit:** the default choice, because it can combine both changes. The risk is leaving a conflict marker or a mistake in the file, so the result has to be tested.
- **`--ours` / `--theirs`:** useful when one complete version of the file is correct, for example a generated file. It is dangerous in other cases, because it also discards changes that did not conflict, as happened with line 6.
- **`-X ours` / `-X theirs`:** useful when it is known in advance which side has priority. It discards the other side of each conflict without stopping, so nobody reviews what was lost.
- **Merge tool:** useful for long conflicts, because it shows the versions side by side. Accepting one side with a click has the same risk as `--ours`.
- **`git merge --abort`:** the right choice when it is not clear which change is correct. It returns to the state before the merge, so that the other author can be asked first.

### Other kinds of conflicts

| Type | Branches | What Git did | Resolution |
|------|----------|--------------|------------|
| modify/delete | `x-delete` into `y-modify` | Stopped. There are no markers in the file, because the question is whether it should exist. | Kept the file with `git add notes.txt`, because the other branch was still changing it. `git rm notes.txt` would have deleted it. |
| add/add | `x-todo` into `y-todo` | Stopped. Both branches created `todo.txt`, so there is no common version to compare with. | Kept the lines of both files. |
| rename/modify | `x-rename` into `y-edit` | Merged automatically. Git detected the rename and applied the change to `docs.txt`. | Not needed; I only checked the content. |

### Conflicts during rebase and cherry-pick

Both were solved by combining the two changes in `line 2 (A and B)`. The difference is what `HEAD` means:

| Operation | Branch | `HEAD` ("ours") | Other side ("theirs") |
|-----------|--------|-----------------|-----------------------|
| `git rebase branch-b` | `rebase-demo` | `line 2 (B)`: the branch I was moving onto | `line 2 (A)`: my own commit |
| `git cherry-pick branch-b` | `pick-demo` | `line 2 (A)`: my own branch | `line 2 (B)`: the commit being copied |

A cherry-pick works like a merge in this respect. In a rebase the sides are swapped, so `--ours` would keep the other branch's version and not mine.

### Unrelated histories

Git merges two branches by comparing them with their nearest common ancestor. If there is none, it refuses to merge them:

```text
$ git merge-base main standalone
$ git merge standalone
fatal: refusing to merge unrelated histories
```

`git merge-base` printed nothing, because `standalone` is an orphan branch with its own root commit.

The same problem was reproduced in [branching-unrelated-demo](https://github.com/IbaiZJ/branching-unrelated-demo), which was created twice: on GitHub with a README, and locally with `git init`. It was solved in three ways, each one on its own branch:

| Branch | Commands | Result |
|--------|----------|--------|
| `way1-merge` | `git merge origin/main --allow-unrelated-histories` | Both histories are kept and joined by a merge commit. `README.md` had an add/add conflict. |
| `way2-rebase` | `git rebase --onto origin/main --root` | A straight line: the GitHub commit first and the local commits after it, with new hashes. `README.md` had the same conflict. |
| `way3-pick` | `git switch -c way3-pick origin/main` and `git cherry-pick main` | Only the commit that adds `app.txt` was copied. There was no conflict. |

Before, `git merge-base main origin/main` printed nothing. After each solution, `git merge-base <branch> origin/main` prints `ca8463f`, the root commit created on GitHub.

```text
* 54c9988 (HEAD -> way2-rebase, origin/way2-rebase) Remove conflict markers from README
* e60f20b Add mock application
* f951b20 Add local README
| * 0e0b412 (origin/way3-pick, way3-pick) Add mock application
|/
| *   2ee5270 (origin/way1-merge, way1-merge) Merge remote-tracking branch 'origin/main' into way1-merge
| |\
| |/
|/|
* | ca8463f (origin/main, origin/HEAD) Initial commit
 /
* b214ae5 (main) Add mock application
* 8d2b37a Add local README
```

On `way2-rebase` I first committed `README.md` with the conflict markers still inside, and corrected it in `54c9988`. `git add` marks a file as solved without checking its content, so it is worth running `git diff --check` before it.

The problem is avoided by creating the GitHub repository empty and pushing the local one, or by cloning the GitHub repository instead of running `git init`.

### Preventing conflicts

- Integrate often: update the branch before starting to work and before pushing.
- Keep branches and commits small and focused on one issue.
- Divide the work by feature, so that two people rarely edit the same file.
- Do not mix reformatting with other changes.
- Do not commit generated files.
- Talk to the author of the other change before discarding it.
