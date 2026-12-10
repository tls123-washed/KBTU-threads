# Backend (API) tests and bugs found

**Owner:** Egor (25B152277). **Code:** [`tests/test_pilot.py`](../../tests/test_pilot.py) (15 tests) and [`tests/test_api_regressions.py`](../../tests/test_api_regressions.py) (5 tests). **Reproduction of the bugs before the fixes:** [`tests/reports/bugs-before.json`](../../tests/reports/bugs-before.json).

The tests call the real FastAPI app through `TestClient` and use a real PostgreSQL database whose name must end with `_test`. The suite refuses to run on any other database, so it can never touch the main data.

## Result: 20 / 20 passed

```
python -m unittest discover -s tests -p "test_*.py" -v
Ran 20 tests in 13.9s
OK
```

| # | Test | What it proves |
| --- | --- | --- |
| 1 | `test_site_opens_without_a_gateway_password` | The site opens for everyone; there is no shared password |
| 2 | `test_guest_startup_does_not_wait_for_database` | A guest sees the login page even if the database is down |
| 3 | `test_session_bootstrap_is_a_hint_not_authentication` | A fake cookie does not give access |
| 4 | `test_registration_and_session` | Sign-up, login, logout and session cookie |
| 5 | `test_registration_validation_without_a_code` | Other email domains, a too-long password, an unknown faculty and an old "code" field are rejected; email is saved in lower case and the password only as a hash |
| 6 | `test_email_codes_are_removed_even_with_legacy_configuration` | The old email-code route stays removed |
| 7 | `test_microsoft_signup_login_and_replay` | Microsoft login with a mocked provider; a used login link cannot be replayed |
| 8 | `test_microsoft_guest_and_explicit_link` | An existing account is linked to Microsoft only when the user asks |
| 9 | `test_social_and_last_seat` | Communities, posts, anonymity, hashtags, likes, follows; two students race for the last seat and only one wins |
| 10 | `test_site_moderator_can_create_events_and_revocation_is_immediate` | Who may publish events; revoking a role works at once |
| 11 | `test_admin_panel_event_crud_and_roles` | Admin panel: event create/read/update/delete and role changes |
| 12 | `test_profile_photo_replacement_and_anonymous_posts` | Profile photo upload and replacement; guests cannot see photos; anonymous posts hide the author |
| 13 | `test_event_archive_cover_and_check_in` | Event cover, archive and check-in |
| 14 | `test_moderator_can_delete_only_with_current_permissions` | Moderators delete posts only while they still have the role |
| 15 | `test_pagination_with_equal_timestamps_and_removed_cursor` | Feed pages have no duplicates or gaps |
| 16 | `test_bug1_hashtag_search_is_exact` | Regression test for bug 1 |
| 17 | `test_bug2_last_admin_cannot_leave_community` | Regression test for bug 2 |
| 18 | `test_bug3_new_event_is_reachable_beyond_first_page` | Regression test for bug 3 |
| 19 | `test_user_cannot_follow_themselves` | Following yourself returns 422 and saves nothing |
| 20 | `test_guest_cannot_change_data` | Without a session, posting, liking, deleting, creating a club and the admin API all return 401 |

## Three bugs found

| # | Bug (schema version 9) | How it was reproduced | Fix | Test |
| --- | --- | --- | --- | --- |
| 1 | Searching `#python` also returned posts with `#pythonics` | Two posts with similar tags; the exact-tag search returned both (`exact_tag_returned_two_prefix_matches: true`) | A single `#tag` query now goes to the exact-hashtag search in PostgreSQL | #16 and browser scenario 16 |
| 2 | The last admin could leave a community, so it had **0 admins** | Leave request returned 204; `remaining_community_admins: 0` | The SQL procedure `set_membership` locks the community row and refuses; the API returns 409 | #17 and browser scenario 17 |
| 3 | A new event later than the first page of events could not be seen after publishing | `new_event_missing_on_redirect_page: true` | The server returns the new `event_id` and the browser opens that event | #18 and browser scenario 18 |

All three bugs were reproduced on the old version first and saved to `bugs-before.json`. After the fixes the same checks pass.
