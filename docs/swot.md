# SWOT analysis

**Owner:** Egor (25B152277).

| | Helpful | Harmful |
| --- | --- | --- |
| **Internal** | **Strengths**<br>• Only `@kbtu.kz` accounts: a trusted, campus-only audience<br>• Threads, communities, search and event tickets in one app<br>• Event rules (seat limit, one ticket each, last seat) are enforced inside PostgreSQL, so they cannot be broken by two clicks at the same time<br>• Admin panel for moderators<br>• Russian and English, phone and desktop<br>• Already live on the internet and covered by 20 API tests and 20 browser scenarios | **Weaknesses**<br>• The email must end with `@kbtu.kz`, but we do not send a confirmation email yet, so we do not prove that the person owns the mailbox<br>• Free hosting: slower responses and a cold start after sleep<br>• No push notifications and no app in the app stores<br>• Paid tickets are designed but not built<br>• Small student team; support depends on us |
| **External** | **Opportunities**<br>• Closed beta with 3–5 KBTU clubs, then the whole university<br>• Partnership with the student council for official event announcements<br>• Paid tickets for big events (the payment design is ready)<br>• Attendance analytics for organizers<br>• The same model can be offered to other universities in Kazakhstan | **Threats**<br>• Cold start: students already live in Telegram, and a social app is useless while it is empty<br>• Spam and fake accounts if moderation is slow<br>• Limits of the free Render and Neon plans when many students join<br>• Personal data: we must protect accounts and follow university rules<br>• The university could add similar features to its official app |

## What we do about it

| Risk | Action |
| --- | --- |
| Cold start | Launch with active clubs first: each club brings its members and events |
| No email confirmation | Add a one-time link sent to the `@kbtu.kz` mailbox before a public launch |
| Spam | Moderators can delete any post and remove roles at once; all writes require a signed-in KBTU account |
| Free-tier limits | Move the web service to the same region as the database and to a paid plan when usage grows |
