# Sprint 2 verification and requirement map

**CSE 305 · Assignment 4 · Option B · 29 December 2026**

[PR #2](https://github.com/KimRuntime/Site-Yonetim-Application/pull/2) targets `develop` from `feature/sprint2` and awaits independent review. The increment builds on [Sprint 1 at cce60b6](https://github.com/KimRuntime/Site-Yonetim-Application/commit/cce60b61bbc92dde0586466c27c52aca0537c782). The final code at [f7bfdb8](https://github.com/KimRuntime/Site-Yonetim-Application/commit/f7bfdb82499a1b5959f2a0a1866a2309ebecc25b) includes the US09 correction and its five regression tests.

The [push run](https://github.com/KimRuntime/Site-Yonetim-Application/actions/runs/52582360305) and [PR run](https://github.com/KimRuntime/Site-Yonetim-Application/actions/runs/52582369852) for f7bfdb8 both passed 38 JUnit and 33 Django tests. Each run confirmed the seeded local health response and login form over HTTP. Neither ran the hosted Render check. The documentation commit follows f7bfdb8 directly. See [PR checks](https://github.com/KimRuntime/Site-Yonetim-Application/pull/2/checks) or the submitted `evidence/github-ci.txt` for the final commit and CI results.

## Local results

| Check | Result |
|---|---|
| JDK 21, Maven 3.9.9, JUnit Jupiter 5.11.3 | 26 earlier tests and 12 Sprint 2 tests passed |
| Python 3.12.14, Django 6.0.11, SQLite | 18 earlier tests and 15 Sprint 2 tests passed |
| Total | 71 passed, zero failures, errors or skips |
| JaCoCo 0.8.12 | 609/684 lines and 279/370 branches covered in Java |
| Django checks | No system check issues or pending model changes |
| Local release | Executable JAR, fresh web launch, seeded data, health response and login form verified |

The ZIP contains test results and coverage under `evidence/`. See the [run instructions](../../README.md) to reproduce the checks.

| Story | Priority and points | Trello member | Board state | Acceptance evidence |
|---|---|---|---|---|
| [US14](https://trello.com/c/8HJxWdb4) | Should · 5 | Ayhan Yakan | Review / Testing | Preview, occupied-only and all-unit batches, duplicate prevention, stale or expired input, rollback and resident visibility |
| [US27](https://trello.com/c/HrSbdWmy) | Should · 3 | Nazife Kaya | In Progress | Local demo passed. The historical login page responded, but the health endpoint timed out and returned 404 on retry. Hosting remains open. |
| [US19](https://trello.com/c/8ZAvlw0I) | Could · 3 | Mustafa Ege Türker | Review / Testing | Reconciled November totals, empty month and site isolation. The same 60-unit check used 79 queries at e131058 and 17 after the refactor. |
| [US09](https://trello.com/c/FYlyukoA) | Should · 1 | Ayhan Yakan | Review / Testing | Java now rejects malformed domains and preserves both fields on failure. Both suites check valid, blank and overlength values, email syntax and permission boundaries. |

The [Trello board](https://trello.com/b/TJRYcEA2) now reflects the task plan on page 3. On 29 December the existing board member Ayhan Yakan was assigned to US14 and US09. US19 and US27 retained their leads. Each card preserves its original description and now includes the plan and verification results. The four notes and two assignments leave list history unchanged. The Sprint 2 commits show one author identity. Task assignments do not establish individual authorship or peer approval.

## Burndown method

The [event CSV](burndown.csv) records only the four observed list moves and the starting state implied by their origin lists. Rows follow Trello event order in Türkiye time. The first row has no invented timestamp. The pre-review series counts the points in Product Backlog or In Progress. The open series counts all selected points that have yet to meet the team's Definition of Done.

Nine points reached Review / Testing. US27 accounts for the three points in progress. The [earlier local build check](https://trello.com/c/EtjsRcF6) in Done has no story points. The [review task](https://trello.com/c/2OCVR44Z) remains in To Do. All twelve story points remain open under the team's review and merge rule. The available movements establish an end-of-session record only. They cannot demonstrate continuous tracking or daily velocity.

## Instructor requirement map

| Option B requirement | Evidence in the [report](CSE305_Assignment4_Sprint2_Report.pdf) |
|---|---|
| Consistency with earlier assignments | Pages 1–3 and 14–17. [Agile plan](../agile_project_documents.md) and [Sprint 1 report](../assignment3_sprint1_report.md) supply D01–D09 and BR01–BR14. The original Assignment 1 document was unavailable for direct comparison. |
| System sequence diagrams | Pages 7–13. [Editable diagrams](sequences.md) include EN01 and US01–US27, each with a separate main scenario. |
| Design class diagram | Pages 14–17. Four linked views show ten entities, visibility, attributes, operations, associations, multiplicities, inheritance, composition, and the Java and Django designs. |
| Backlog refinement, goal and capacity | Pages 1–3. Sprint 1 recorded 24 items worth 65 points. Four deferred stories total 12 points. Page 2 compares estimates and lists follow-up work. |
| Stories, acceptance criteria and task assignments | Page 3. The planned breakdown and the recorded Trello assignments are distinguished. |
| Board tracking and burndown | Page 4. Board and story links, recorded moves and tracking limits are included. |
| Integrated implementation, testing and Git link | Pages 1 and 5. The ZIP includes runnable source, both suites, the JAR, coverage and the private project links. |
| Working increment, review and retrospective | Pages 5–6. The demo, open release work and outcomes for all three earlier improvement commitments are included. |
