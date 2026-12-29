# System sequence diagrams

Each scenario is independent. The system boundary includes the user interface. The arrows express user intent. Each dashed response is observable by the actor. EN01 covers the technical enabler.

## Access and site setup

### EN01 · Project and model setup

D01–D09

```mermaid
sequenceDiagram
    actor A as Developer
    participant S as Site Management
    A->>S: prepareIncrement(Java 21, Python 3.12)
    S-->>A: Maven build and Django schema ready
    A->>S: verifyIncrement()
    S-->>A: Build and test results
```

### US01 · Manager sign-in

D03 · D05

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: signIn(deniz, credentials)
    S-->>A: Authenticated manager session
    A->>S: openOverview()
    S-->>A: Site controls and occupancy
```

### US02 · Resident sign-in

D03 · D04

```mermaid
sequenceDiagram
    actor A as Resident
    participant S as Site Management
    A->>S: signIn(ayse, credentials)
    S-->>A: Authenticated resident session
    A->>S: openMyHome()
    S-->>A: Active unit A-12 and personal requests
```

### US03 · Register site

D01

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: registerSite(name, address)
    S-->>A: Site registered with name and address
    A->>S: viewSite()
    S-->>A: Example Residential Complex, Aydın
```

## Buildings and people

### US04 · Add a block

D01 · BR08

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: addBlock(site, "A")
    S-->>A: Block A registered in this site
    A->>S: viewBlocks(site)
    S-->>A: Block A appears once
```

### US05 · Register a unit

D02 · BR08

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: addUnit(A, 12, floor 3)
    S-->>A: A-12 created with no residents
    A->>S: viewUnit(A-12)
    S-->>A: Vacant, floor 3
```

### US06 · Inspect occupancy

D02 · D04

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: getOccupancySummary(site, today)
    S-->>A: 60 units, 3 occupied, 57 vacant
    A->>S: viewUnit(A-12)
    S-->>A: Current residents, dues and requests
```

### US07 · Register a person

D03

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: registerPerson(name, phone, email)
    S-->>A: New person registered
    A->>S: viewPeople()
    S-->>A: Contact and current roles
```

## Management and occupancy

### US08 · Assign a new manager

D05 · BR05, 07, 13

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: endManagementAssignment(Canan, 31 Dec 2025)
    S-->>A: End date recorded, history retained
    A->>S: assignManager(site, Deniz, 1 Jan 2026)
    S-->>A: Deniz active from 1 January
```

### US10 · Start a residency

D04 · BR05, 06

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: recordResidency(A-12, Ayşe, 1 Sep 2026)
    S-->>A: Residency recorded
    A->>S: viewUnit(A-12)
    S-->>A: Ayşe active from 1 September
```

### US11 · Record a move-out

D04 · BR07

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: endResidency(Kemal, 31 Aug 2026)
    S-->>A: End date inclusive, ledger retained
    A->>S: viewHistory(A-12)
    S-->>A: Kemal’s earlier stay remains visible
```

### US12 · Read unit history

D04 · BR07

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: viewUnit(A-12)
    S-->>A: Current occupants and unit summary
    A->>S: viewHistory(A-12)
    S-->>A: Kemal ended in August, Ayşe started in September
```

## Charges, receipts and statements

### US13 · Record one charge

D06 · BR01, 09

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: createDuesCharge(A-12, Nov, 1000, 10 Nov)
    S-->>A: One November charge created
    A->>S: viewUnitCharges(A-12)
    S-->>A: TRY 1,000 due before any payments
```

### US15 · Inspect a charge

D06–D07 · BR03, 04

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: viewUnitCharges(A-12)
    S-->>A: November and December charges
    A->>S: viewCharge(November)
    S-->>A: TRY 1,000 paid, TRY 0 outstanding, settled
```

### US16 · Record partial payments

D07 · BR01–03, 14

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: recordPayment(Nov, Ayşe, 400, P001)
    S-->>A: TRY 600 outstanding
    A->>S: recordPayment(Nov, Ayşe, 600, P002)
    S-->>A: TRY 0 outstanding, settled
```

### US17 · Read a private statement

D04 · D06–D07

```mermaid
sequenceDiagram
    actor A as Resident
    participant S as Site Management
    A->>S: getResidentUnitStatements(today)
    S-->>A: A-12 is accessible to Ayşe
    A->>S: viewStatement(A-12)
    S-->>A: November receipts and December balance
```

## Debt and maintenance

### US18 · Find overdue units

BR04

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: getOverdueUnitSummaries(site, Nov)
    S-->>A: B-05 TRY 1,000, then C-03 TRY 700
    A->>S: filterByBlock(C)
    S-->>A: C-03 with TRY 700 overdue
```

### US20 · Report a fault

D08 · BR10

```mermaid
sequenceDiagram
    actor A as Resident
    participant S as Site Management
    A->>S: submitMaintenanceRequest(A-12, subject, details)
    S-->>A: Request dated today with status Open
    A->>S: viewMyRequests()
    S-->>A: Leaking tap listed for A-12
```

### US21 · Filter requests

D08

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: listMaintenanceRequests(site, Open, A)
    S-->>A: Matching open requests in block A
    A->>S: viewRequest(leakingTap)
    S-->>A: Unit, description and current status
```

### US22 · Resolve a request

D08 · BR11

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: updateMaintenanceRequestStatus(tap, InProgress)
    S-->>A: Status is In Progress
    A->>S: updateMaintenanceRequestStatus(tap, Resolved)
    S-->>A: Status is Resolved
```

## Resident updates and demo data

### US23 · Track a request

D08 · BR07

```mermaid
sequenceDiagram
    actor A as Resident
    participant S as Site Management
    A->>S: viewMyRequests()
    S-->>A: Own submitted requests
    A->>S: viewRequest(leakingTap)
    S-->>A: Latest status visible to the submitter
```

### US24 · Publish a notice

D09 · BR12

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: publishAnnouncement(site, title, message)
    S-->>A: Water Maintenance published with date
    A->>S: viewAnnouncements(site)
    S-->>A: Notice available to active residents
```

### US25 · Read site notices

D09 · D04

```mermaid
sequenceDiagram
    actor A as Resident
    participant S as Site Management
    A->>S: getAnnouncementsNewestFirst(site)
    S-->>A: Notices sorted by publication date
    A->>S: readAnnouncement(waterMaintenance)
    S-->>A: Message, author and date
```

### US26 · Seed the Aydın example

Domain example §6

```mermaid
sequenceDiagram
    actor A as Developer
    participant S as Site Management
    A->>S: seedDemo(empty installation)
    S-->>A: 60 units, six people and sample ledgers
    A->>S: inspectFixture(A-12)
    S-->>A: Ayşe, P001, P002 and the leaking tap
```

## Sprint 2 manager and release flows

### US14 · Generate monthly charges

D06 · BR01, 09

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: previewCharges(Dec, 1000, 31 Dec, occupied only)
    S-->>A: B-05 and C-03 ready, A-12 skipped, 57 excluded
    A->>S: confirmCharges(previewToken)
    S-->>A: 2 created, 1 skipped, TRY 2,000 added
```

### US27 · Start and verify the demo

EP10 · Local release

```mermaid
sequenceDiagram
    actor A as Operator
    participant S as Site Management
    A->>S: startDemo(clean installation)
    S-->>A: Migrations and example data ready
    A->>S: checkRelease(health, login)
    S-->>A: Sprint 2 marker and login form, both HTTP 200
```

### US19 · Reconcile a billing month

D06–D08 · BR03

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: getPeriodSummary(site, Nov 2026)
    S-->>A: TRY 3,000 charged, 1,300 collected, 1,700 due
    A->>S: selectPeriod(Dec 2026, before batch)
    S-->>A: TRY 1,000 due, current request count unchanged
```

### US09 · Correct contact details

D03 · BR07

```mermaid
sequenceDiagram
    actor A as Manager
    participant S as Site Management
    A->>S: viewContact(Ayşe)
    S-->>A: Current phone and email
    A->>S: editContact(Ayşe, newPhone, newEmail)
    S-->>A: Contact saved, login and residency unchanged
```

