# User flow: a new student's first event

**Owner:** Egor (25B152277).

![User flow](user-flow.png)

GitHub also draws the same diagram from this source:

```mermaid
flowchart TD
    A([Student opens campus-threads site]) --> B{Has an account?}
    B -- No --> C[Sign up: @kbtu.kz email, password,<br/>faculty, year]
    C --> D{Email ends with @kbtu.kz?}
    D -- No --> C1[Error: only KBTU addresses] --> C
    D -- Yes --> F
    B -- Yes --> E[Log in] --> F[Home feed]
    F --> G[Search: #hashtag, club or event]
    F --> H[Read a thread · like · reply · follow]
    G --> I[Community page] --> J[Join the community] --> K[Post in the community]
    G --> L[Event page]
    F --> L
    L --> M{Seats left?}
    M -- No --> M1[Message: no seats left]
    M -- Yes --> N[Get a free ticket]
    N --> O[Ticket appears in My tickets]
    O --> P[Organizer checks the ticket in at the door]
    P --> Q([Event moves to the archive with attendance])
    classDef start fill:#e8f5e9,stroke:#2e7d32
    classDef err fill:#fdecea,stroke:#c62828
    class A,Q start
    class C1,M1 err
```

## Steps and what the system checks

| Step | Screen | Check in the system |
| --- | --- | --- |
| Sign up | Registration form | Email must end with `@kbtu.kz` (API and a database `CHECK`); username 3–30 characters; password stored as a bcrypt hash |
| Feed | Home | Only signed-in users; new posts appear in about 4 seconds without reloading |
| Search | Search box | `#tag` finds that exact hashtag; plain text searches people, threads, communities and events |
| Join a community | Community page | Membership is saved; posting inside a community requires membership |
| Get a ticket | Event page | Event row is locked; one ticket per student; no ticket when seats run out (HTTP 409) |
| Check-in | Organizer's event page | Only the organizer of this event or a site moderator; each ticket can be checked in once |
| Archive | Events → Archive | Past events stay in the database with the number of tickets and check-ins |

## Pain points we removed

| Before (Telegram + Google Forms) | Now (Campus Threads) |
| --- | --- |
| Find the right chat link from friends | Search the whole campus from one box |
| Register in a Google Form, no confirmation | Ticket appears in **My tickets** at once |
| Organizer counts names in a spreadsheet | Seat limit and check-in work automatically |
| Announcement lost among other messages | Event page and the event archive stay available |
