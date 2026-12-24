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

## Example: release v0.1.0

Issue #115 followed these steps up to the first release: [v0.1.0](https://github.com/IbaiZJ/Algebra-Applied-DevOps/releases/tag/v0.1.0).

Output of `git log --oneline --graph --decorate --all` after the release:

```text
* 5cf46d5 (HEAD -> main, tag: v0.1.0, origin/main, origin/HEAD) docs: complete Git workflow document (#115) (#118)
* e810cd9 chore: ignore editor settings and log files (#116) (#117)
| * 52ec30e (origin/115-chore-git-workflow) docs: describe workflow from issue to release (#115)
| * bad92c2 docs: align commit examples with the convention (#115)
| * 1615465 docs: define commit convention (#115)
|/
| * 2dbc96f (origin/116-ignore-editor-settings-and-log-files) chore: ignore editor settings and log files (#116)
|/
* 1a5afe4 docs: add activity diagram and fix branch naming example (#113) (#114)
* 1ac28c5 docs: add measured Docker image sizes (#111) (#112)
* 22b0206 feat: containerize frontend and API (#110)
* b00643c docs: fix stack document link in README (#100) (#101)
*   1a41623 Merge pull request #99 from IbaiZJ/98-chore-branching-strategy
|\
| * c793c6f docs: define branching strategy (#98)
|/
*   2477fc5 Merge pull request #97 from IbaiZJ/96-chore-fix-issue-templates
|\
| * 1afcaf3 docs: fix branch name and DoD link in issue templates (#96)
|/
* 5c06d9b docs: define branch naming convention (#N)
* 11b970f Delete Lab 7 and Lab 8 PDF files as part of the curriculum update for Applied DevOps exercises.
* 216047e Add Lab 7 and Lab 8 documents for Applied DevOps exercises on automated testing and publishing artifacts
* 299a16c Change the first line of README.md for Lab 4 task 2.3
* b9b942d (conflict-demo) Add labs .md to the repo
* 9a5f849 Add git-workflow.md file
* 4e6e86a Created git-workflow.md document
* 6726f00 Create .gitignore
* 1546578 Update Functional requirements
* 34552cb Add planning documentation for project processes, task decomposition, estimation, sprint backlogs, and technology stack
* eb1cb1a Agregar archivo Lab2.md con gestión de pacientes y escalas de dificultad
* f1058ed Update readme
* 0ade5a9 Initial readme
* 80fa724 first commit
```

The branches of issues #115 and #116 end without a merge line because they were squashed: each one became a single commit on `main`.
