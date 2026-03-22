import os
import unittest


os.environ.setdefault("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/todo_app")

from app import app
from db import get_db_connection, init_db


class TodoApiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        cls.client = app.test_client()

    def setUp(self):
        with get_db_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("TRUNCATE TABLE items RESTART IDENTITY")
            connection.commit()

    def test_health_endpoint(self):
        response = self.client.get("/healthz")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_create_and_fetch_item(self):
        create_response = self.client.post(
            "/items",
            json={"title": "Buy groceries", "description": "Milk and eggs"},
        )

        self.assertEqual(create_response.status_code, 201)
        created_item = create_response.get_json()["item"]
        self.assertEqual(created_item["title"], "Buy groceries")
        self.assertEqual(created_item["description"], "Milk and eggs")
        self.assertFalse(created_item["completed"])

        list_response = self.client.get("/items")

        self.assertEqual(list_response.status_code, 200)
        payload = list_response.get_json()
        self.assertEqual(len(payload["items"]), 1)
        self.assertEqual(payload["items"][0]["id"], created_item["id"])

    def test_complete_and_delete_item(self):
        create_response = self.client.post(
            "/items",
            json={"title": "Ship release", "description": "Run deployment"},
        )
        item_id = create_response.get_json()["item"]["id"]

        complete_response = self.client.patch(f"/items/{item_id}/complete")
        self.assertEqual(complete_response.status_code, 200)
        self.assertTrue(complete_response.get_json()["item"]["completed"])

        delete_response = self.client.delete(f"/items/{item_id}")
        self.assertEqual(delete_response.status_code, 200)

        list_response = self.client.get("/items")
        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(list_response.get_json()["items"], [])

    def test_rejects_invalid_payload(self):
        response = self.client.post("/items", json={"title": "   "})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"], "Title is required.")


if __name__ == "__main__":
    unittest.main()
