import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    from fastapi.testclient import TestClient
    from app.main import app
    HAS_API = True
except Exception:
    HAS_API = False


@unittest.skipUnless(HAS_API, "FastAPI not installed")
class TestApi(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        body = self.client.get("/health").json()
        self.assertEqual(body["status"], "ok")
        self.assertEqual(body["network_calls"], 0)

    def test_check_endpoint(self):
        response = self.client.post("/api/check", json={
            "answer": "An adult return ticket costs 18 dollars.",
            "sources": [{"title": "Timetable",
                         "text": "A return ticket costs 18 dollars "
                                 "for adults."}],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["counts"]["supported"], 1)

    def test_demo_endpoint(self):
        body = self.client.get("/api/demo").json()
        self.assertEqual(len(body["result"]["claims"]), 3)


if __name__ == "__main__":
    unittest.main()
