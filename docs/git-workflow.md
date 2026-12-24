# Git workflow

This document describes how the team works with Git and GitHub in this repository.

## Branch naming convention

`main` is the only permanent branch. Changes reach `main` only through a pull request; nobody commits directly to it.

Every other branch is short-lived and follows this pattern:

```text
<issue-number>-<id>-<short-description>
```

| Part | Rule | Example |
|------|------|---------|
| `issue-number` | GitHub issue number. Always first, so automation (CI/CD) can read it from the branch name. | `18` |
| `id` | Backlog identifier from the task decomposition, in lowercase, with dots replaced by hyphens. Work without an identifier uses `bug` for bugs and `chore` for documentation or configuration. | `us-03`, `t-03-2`, `bug`, `chore` |
| `short-description` | Two to four words, lowercase, separated by hyphens, no accents or spaces. | `patient-form` |

Examples:

```text
15-us-03-register-patient     user story without sub-tasks
18-t-03-2-patient-form        task T-03.2 of US-03
22-bug-appointment-overlap    bug
25-chore-branch-convention    documentation or configuration
hotfix/1.0.1                  urgent fix of a released version, created from main
```

Rules:

- One branch per task, or per small user story that has no tasks.
- Create the branch from its issue (**Development → Create a branch**) or with `gh issue develop <n> --name <branch> --base main --checkout`, always from an up-to-date `main`. A branch created only with `git checkout -b` is not linked to the issue.
- Reference the issue in commit messages, for example `docs(planning): update sprint backlog (#18)`.
- Open the pull request into `main` with `Closes #<n>` in the description, so the issue closes on merge.
- Delete the branch after the pull request is merged.

## Commit convention

Commit messages follow the Conventional Commits style:

```text
<type>(<scope>): <description> (#<issue-number>)
```

| Part | Rule | Example |
|------|------|---------|
| `type` | `feat`, `fix`, `docs`, `test`, `refactor`, `ci` or `chore`. | `feat` |
| `scope` | Optional. The part of the project that changes. | `api`, `frontend` |
| `description` | Imperative mood, lowercase, no final period. | `add patient form` |
| `issue-number` | The issue that the commit belongs to. | `#18` |

Each commit contains one logical change. Secrets, dependencies and generated files are never committed.

## From issue to release

1. **Issue.** Choose an issue from the current sprint and move it to `In Progress` on the project board.
2. **Branch.** Create the branch from the issue, then run `git fetch origin` and `git switch <branch>`.
3. **Commit.** Make small commits with one logical change each, and reference the issue in the message.
4. **Interruptions.** For an urgent fix, run `git stash push -u`, fix it on its own branch, return and run `git stash pop`.
5. **Push.** Run `git push`. If it is rejected, run `git pull --rebase`, resolve any conflicts and push again. Never use plain `--force`.
6. **Pull request.** Open it into `main` with `Closes #<n>`, move the card to `In Review` and review the full diff.
7. **Merge.** Use squash and merge. The issue closes and the card moves to `Done`.
8. **Sync.** Run `git switch main` and `git pull --prune`, then delete the local branch with `git branch -D <branch>`.
9. **Release.** Create an annotated tag on `main`, push it and publish a GitHub Release. The release rules are in [branching-strategy.md](branching-strategy.md#4-release-rules).
