# Site Yönetim Uygulaması | Residential Complex Management

CSE 305 Software Engineering • Assignment 4 • Agile Sprint 2 • Aydın Adnan Menderes University

Ayhan Yakan (241805017) · Mustafa Ege Türker (241805034) · Nazife Kaya (241805082)

[Report and UML](docs/sprint2/CSE305_Assignment4_Sprint2_Report.pdf) · [28 editable sequence diagrams](docs/sprint2/sequences.md) · [Verification and requirement map](docs/sprint2/verification.md) · [Trello board](https://trello.com/b/TJRYcEA2) · [Sprint 2 review PR](https://github.com/KimRuntime/Site-Yonetim-Application/pull/2)

[Commit f7bfdb8](https://github.com/KimRuntime/Site-Yonetim-Application/commit/f7bfdb82499a1b5959f2a0a1866a2309ebecc25b) includes the US09 contact validation correction, three new Java tests and two new Django tests. The [push run](https://github.com/KimRuntime/Site-Yonetim-Application/actions/runs/52582360305) and [PR run](https://github.com/KimRuntime/Site-Yonetim-Application/actions/runs/52582369852) each passed 38 JUnit and 33 Django tests. GitHub skipped the hosted check. The ZIP includes the full documentation commit ID and final run links in `evidence/github-ci.txt`.

## Run the web demonstration

From the extracted project folder, run `python demo.py` using Python 3.12 or newer. On systems where Python is named `python3`, run `python3 demo.py`. The first install requires internet access. The launcher prepares a virtual environment, installs dependencies, migrates SQLite and creates the fictional example if the store is empty. Stop with Ctrl+C. Existing demo data is retained between runs. Use a fresh extraction to repeat the original example.

Open [the local portal](http://127.0.0.1:8000/). The manager is `deniz`. Residents include `ayse` and `mehmet`. The fictional demo password is `demo-pass-2026`. Do not use real residents or payment data. From a second terminal run `python demo.py --smoke http://127.0.0.1:8000` to verify readiness and the login form.

1. US19. On Overview choose November 2026. Verify TRY 3,000 charged, 1,300 collected and 1,700 outstanding. Open A-12 and C-03 to inspect receipts P001–P003.
2. US14. Generate December 2026 charges of TRY 1,000 due 31 December 2026. Uncheck vacant units and preview. A-12 already has a charge. Confirm B-05 and C-03. Repeat the preview to see zero new charges. Sign in as mehmet to see B-05.
3. US09. As deniz, change Ayşe’s phone in People and try `bad@example..com` or `bad@-example.com`. Reopen her record to verify that neither field changed. A valid correction such as `ayse.kaya+dues@example.org` preserves her login and residency.
4. US27. Use the local web demo and executable JAR for assessment. The [historical host](https://site-yonetim-demo.onrender.com/) served the login form but returned 404 for `/health/` on retry. The hosted release remains pending.

## Build the Java 21 increment

Use a JDK 21 installation. The Maven wrapper downloads Maven 3.9.9 and its dependencies. On Windows run the following in PowerShell.

~~~powershell
.\mvnw.cmd -B -Pcoverage clean verify
java -jar target\site-yonetim-application-1.1.0-SPRINT2.jar
~~~

On Linux or macOS use `sh mvnw -B -Pcoverage clean verify` then `java -jar target/site-yonetim-application-1.1.0-SPRINT2.jar`. The submitted ZIP also includes a prebuilt JAR in the demo directory for an offline run with Java 21. The Java core is a standalone in-memory demonstration. Django uses a separate SQLite database. Both follow the same domain rules. The original Java seed has one unresolved request, while Django includes a second intercom issue.

## Reproduce the web tests

After running the launcher, use the virtual environment interpreter. On Linux or macOS replace the interpreter below with `.venv/bin/python`.

~~~powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test -v 2
~~~

The packaged source passed 38 JUnit tests and 33 Django tests with no failures, errors or skips. JaCoCo covered 609 of 684 Java lines (89.0%) and 279 of 370 branches (75.4%). Open `target/site/jacoco/index.html` after building. The ZIP also includes the measured report at `evidence/coverage/index.html`.

## Earlier work

- [Domain rules, Agile plan and backlog](docs/agile_project_documents.md)
- [Sprint 1 report and engineering decisions](docs/assignment3_sprint1_report.md)
- [Sprint 1 PR and history](https://github.com/KimRuntime/Site-Yonetim-Application/pull/1)
- [Sprint 2 branch](https://github.com/KimRuntime/Site-Yonetim-Application/tree/feature/sprint2)

Historical documents retain their original dates and old account links. The current repository is private. Independent peer review and hosted verification remain open.
