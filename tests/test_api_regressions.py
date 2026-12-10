"""Backend regression tests for the three bugs found during API testing, plus two access checks.

Run together with test_pilot.py on a separate database whose name ends with _test:
    python -m unittest discover -s tests -p "test_*.py" -v
"""
import unittest

import psycopg
from fastapi.testclient import TestClient

import test_pilot as base
from server.main import app

ORIGIN = base.ORIGIN


class ApiRegressionTest(unittest.TestCase):
    # Reuse the database setup of the main suite without running its tests twice.
    setUpClass = classmethod(base.PilotTest.setUpClass.__func__)
    setUp = base.PilotTest.setUp
    clear = base.PilotTest.clear
    registration = base.PilotTest.registration
    register = base.PilotTest.register

    def second_client(self):
        client = TestClient(app, base_url=ORIGIN, headers={"Origin": ORIGIN})
        self.enterContext(client)
        return client

    def future(self, days=1):
        with psycopg.connect(self.url) as db:
            return db.execute("SELECT (now() AT TIME ZONE 'Asia/Almaty') + make_interval(days => %s)",
                              (days,)).fetchone()[0]

    def test_bug1_hashtag_search_is_exact(self):
        """Bug 1: searching #python also returned posts tagged #pythonics."""
        self.register(self.client, "tagger")
        exact = self.client.post("/api/posts", json={"content": "Learning #python today"}).json()["post_id"]
        self.client.post("/api/posts", json={"content": "Style guide #pythonics"})
        for params in ({"term": "#python"}, {"tag": "python"}):
            found = [post["post_id"] for post in self.client.get("/api/search", params=params).json()["posts"]]
            self.assertEqual(found, [exact], params)

    def test_bug2_last_admin_cannot_leave_community(self):
        """Bug 2: the only admin could leave, leaving the community with no admin."""
        owner_id = self.register(self.client, "club_owner")
        community = self.client.post("/api/communities", json={"name": "Robotics"}).json()["community_id"]
        left = self.client.put(f"/api/communities/{community}/membership", json={"enabled": False})
        self.assertEqual(left.status_code, 409, left.text)
        with psycopg.connect(self.url) as db:
            role = db.execute("SELECT role FROM community_members WHERE user_id = %s AND community_id = %s",
                              (owner_id, community)).fetchone()
        self.assertEqual(role, ("admin",))

    def test_bug3_new_event_is_reachable_beyond_first_page(self):
        """Bug 3: an event created after a full first page could not be opened right away."""
        self.register(self.client, "organizer")
        with psycopg.connect(self.url) as db:
            db.execute("SELECT campus_api.grant_event_organizer('organizer')")
        for day in range(1, 4):
            event = {"title": f"Early {day}", "venue": "KBTU", "starts_at": self.future(day).isoformat(), "capacity": 5}
            self.assertEqual(self.client.post("/api/events", json=event).status_code, 201)
        late = {"title": "Late event", "venue": "Main hall", "starts_at": self.future(10).isoformat(), "capacity": 5}
        created = self.client.post("/api/events", json=late)
        self.assertEqual(created.status_code, 201, created.text)
        event_id = created.json()["event_id"]
        first_page = [e["event_id"] for e in self.client.get("/api/events", params={"page_size": 3}).json()]
        self.assertNotIn(event_id, first_page)
        opened = self.client.get(f"/api/events/{event_id}")
        self.assertEqual(opened.status_code, 200, opened.text)
        self.assertEqual(opened.json()["title"], "Late event")

    def test_user_cannot_follow_themselves(self):
        user_id = self.register(self.client, "lonely")
        response = self.client.put(f"/api/users/{user_id}/follow", json={"enabled": True})
        self.assertEqual(response.status_code, 422)
        with psycopg.connect(self.url) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM follows").fetchone()[0], 0)

    def test_guest_cannot_change_data(self):
        self.register(self.client, "member")
        post_id = self.client.post("/api/posts", json={"content": "Hello"}).json()["post_id"]
        guest = self.second_client()
        attempts = [
            guest.post("/api/posts", json={"content": "Spam"}),
            guest.put(f"/api/posts/{post_id}/like", json={"enabled": True}),
            guest.delete(f"/api/posts/{post_id}"),
            guest.post("/api/communities", json={"name": "Fake club"}),
            guest.get("/api/admin/events"),
        ]
        self.assertEqual([r.status_code for r in attempts], [401] * len(attempts))
        with psycopg.connect(self.url) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM posts").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT count(*) FROM likes").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
