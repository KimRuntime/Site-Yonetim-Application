# Site Yönetim Uygulaması | Residential Complex Management

CSE 305 Software Engineering • Assignment 4 • Agile Sprint 2 • Aydın Adnan Menderes University

Ayhan Yakan (241805017) · Mustafa Ege Türker (241805034) · Nazife Kaya (241805082)

[Report and UML](docs/sprint2/CSE305_Assignment4_Sprint2_Report.pdf) · [28 editable sequence diagrams](docs/sprint2/sequences.md) · [Trello board](https://trello.com/b/TJRYcEA2) · [Sprint 2 review PR](https://github.com/KimRuntime/Site-Yonetim-Application/pull/2) · [Verified CI run](https://github.com/KimRuntime/Site-Yonetim-Application/actions/runs/52573516150)

## Run the web demonstration

Start in a fresh extracted copy with Python 3.12 or newer and internet access for the initial install. On Windows run `py -3.12 demo.py`. On Linux or macOS run `python3 demo.py`. The launcher prepares a virtual environment, installs dependencies, migrates SQLite and creates the fictional example if the store is empty. Stop with Ctrl+C. Existing demo data is retained between runs.

Open [the local portal](http://127.0.0.1:8000/). The manager is `deniz`. Residents include `ayse` and `mehmet`. The fictional demo password is `demo-pass-2026`. Do not use real residents or payment data. From a second terminal run `python demo.py --smoke http://127.0.0.1:8000` to verify readiness and the login form.

1. US19. On Overview choose November 2026. Verify TRY 3,000 charged, 1,300 collected and 1,700 outstanding.
2. US14. Generate December 2026 charges of TRY 1,000 due 31 December 2026. Uncheck vacant units and preview. A-12 already has a charge. Confirm B-05 and C-03. Repeat the preview to see zero new charges. Sign in as mehmet to see B-05.
3. US09. As deniz, edit Ayşe’s contact in People. An invalid email leaves both fields unchanged. A valid edit preserves her login and residency.
4. US27. Verify the local demo, executable JAR and CI artifacts. The [historical Render URL](https://site-yonetim-demo.onrender.com/) remains unverified for this revision. Hosted smoke checks are separate and require a released build. Use the local demo for assessment.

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

The tested code at `87acabe` passed 35 JUnit tests and 31 Django tests. Run the two suites again after changing source. Java coverage is at `target/site/jacoco/index.html`. The GitHub Actions workflow runs the JAR and smoke-tests a local Gunicorn instance. The Render blueprint waits for branch checks. A separate workflow dispatch on main checks a configured RENDER_ORIGIN only after an authorized release.

## Earlier work

- [Domain rules, Agile plan and backlog](docs/agile_project_documents.md)
- [Sprint 1 report and engineering decisions](docs/assignment3_sprint1_report.md)
- [Sprint 1 PR and history](https://github.com/KimRuntime/Site-Yonetim-Application/pull/1)
- [Sprint 2 branch](https://github.com/KimRuntime/Site-Yonetim-Application/tree/feature/sprint2)

Historical documents retain their original dates and old account links. The current repository is private. Independent peer review and hosted verification remain open.
