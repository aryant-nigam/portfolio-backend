import unittest
from fastapi.testclient import TestClient
from setup import create_app


class TestRAGEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.test_client = TestClient(cls.app)
        cls.client = cls.test_client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.test_client.__exit__(None, None, None)

    def test_01_health_check(self):
        response = self.client.get("/v1/pr-bot/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("status", data)
        self.assertIn("vector_stores_loaded", data)
        self.assertIn("models_initialized", data)
        print("Health Check Response:", data)

    def test_02_async_task_flow(self):
        # 1. Submit async task
        submit_resp = self.client.post(
            "/v1/pr-bot/query/async",
            json={"query": "Summarize skills and technologies"}
        )
        self.assertEqual(submit_resp.status_code, 202)
        submit_data = submit_resp.json()
        task_id = submit_data["task_id"]
        self.assertEqual(submit_data["status"], "PENDING")
        self.assertIn(task_id, submit_data["status_url"])

        # 2. Check task status
        status_resp = self.client.get(f"/v1/pr-bot/query/status/{task_id}")
        self.assertEqual(status_resp.status_code, 200)
        status_data = status_resp.json()
        self.assertEqual(status_data["task_id"], task_id)
        self.assertIn(status_data["status"], ["PENDING", "PROCESSING", "COMPLETED", "FAILED"])
        print("Task Status Response:", status_data)

    def test_03_invalid_task_id(self):
        response = self.client.get("/v1/pr-bot/query/status/non-existent-task-id")
        self.assertEqual(response.status_code, 404)
        data = response.json()
        self.assertIn("error", data)

    def test_04_stream_endpoint(self):
        response = self.client.post(
            "/v1/pr-bot/stream",
            json={"query": "What experience do you have with Python?"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/event-stream", response.headers.get("content-type", ""))
        print("Streaming endpoint returned event-stream successfully.")

    def test_05_direct_query(self):
        response = self.client.post(
            "/v1/pr-bot/query",
            json={"query": "What skills do you have?"}
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("query", data)
        self.assertIn("answer", data)
        self.assertIn("execution_time_ms", data)
        print("Direct Query Response:", data)


if __name__ == "__main__":
    unittest.main()
