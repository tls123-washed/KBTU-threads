# Problem, aim and objectives

## Problem

Student life at KBTU is spread across dozens of Telegram chats, Instagram pages and word of mouth. In our survey of 31 KBTU students (see [research.md](research.md)):

- **80.6%** are unhappy that student communication is split across many chats;
- **80.7%** find it hard to meet students outside their own group;
- **19.4%** have missed an event because they did not see the announcement in time.

Club leaders have the opposite problem. They cannot reach students outside their own chat, and they count event registrations by hand in Google Forms.

## Aim

Build **Campus Threads**, one verified place for KBTU students where they can talk in public threads, find communities and get tickets for campus events. Only people with a `@kbtu.kz` email can join.

## Objectives

| # | Objective | How we measure it | Status |
| --- | --- | --- | --- |
| 1 | Only KBTU students can register | Sign-up accepts only `@kbtu.kz`; the rule is a database `CHECK` constraint as well as an API check | Done |
| 2 | One feed for campus conversation | Threads, replies, likes, follows, hashtags and anonymous posts work; the feed refreshes without reloading | Done |
| 3 | Communities are easy to find | Clubs have their own pages and roles; one search box finds people, threads, communities and events | Done |
| 4 | Event registration without Google Forms | Organizers publish events with a seat limit; students get one free ticket each; the last seat cannot be given twice; tickets are checked in at the door | Done |
| 5 | Moderators control the platform | Admin panel with event CRUD, role management and post deletion | Done |
| 6 | Works for every student | Russian and English interface, mobile and desktop layouts, light and dark themes | Done |
| 7 | Works online, not only on a laptop | Live on Render + Neon, with tested backup and restore | Done |

## Scope

**In scope:** web app for KBTU students, communities, free event tickets, admin panel.

**Out of scope for this course:** paid tickets and online payment (designed in [architecture.md](architecture.md) but not built), push notifications, a mobile app from the app stores, teachers' accounts.

## Stakeholders

| Stakeholder | Need |
| --- | --- |
| Students (1st–2nd year especially) | Find people, clubs and events in one place |
| Club leaders / event organizers | Reach all students, limit seats, see who came |
| Site moderators (student council) | Remove spam, manage roles, see activity |
| University | A safe space limited to verified KBTU accounts |
