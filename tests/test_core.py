import unittest

from fastapi.testclient import TestClient

from gx10_lab.adapters import comparison_adapter_set
from gx10_lab.api import create_app
from gx10_lab.core import Node, load_inventory, memory_budget, render_benchmark_card, run_load_harness, run_matrix
from gx10_lab.orchestrator import InferenceOrchestrator, OrchestrationRequest
from gx10_lab.services import ServiceRequestError


class CoreTests(unittest.TestCase):
    def test_inventory_and_budget_are_validated(self):
        nodes = load_inventory("fixtures/nodes.json")
        self.assertEqual(len(nodes), 8)
        result = memory_budget(Node("n1", 128), 100)
        self.assertTrue(result["within_budget"])
        self.assertEqual(result["available_for_services_gb"], 112)
        with self.assertRaises(ValueError):
            memory_budget(Node("n1", 128), -1)

    def test_orchestration_generates_structured_json_from_real_mock_processing(self):
        result = InferenceOrchestrator().run(
            OrchestrationRequest("test-request", "synthetic-audio", "summary")
        )
        self.assertTrue(result["success"])
        self.assertEqual(result["transcript"]["segments"][0]["id"], "seg-001")
        self.assertTrue(result["structured_output"]["json_valid"])
        self.assertTrue(result["structured_output"]["schema_valid"])

    def test_orchestration_fault_path_measures_invalid_json(self):
        result = InferenceOrchestrator().run(
            OrchestrationRequest("test-fault", "synthetic-audio", force_invalid_json=True)
        )
        self.assertFalse(result["success"])
        report = run_load_harness(4, request_count=8, invalid_every=2)
        self.assertEqual(report["failed_requests"], 4)
        self.assertEqual(report["json_validity_rate"], 0.5)

    def test_matrix_exercises_the_required_concurrency_levels(self):
        matrix = run_matrix(request_count=4)
        self.assertEqual([row["concurrency"] for row in matrix], [1, 2, 4, 8, 12, 16])
        self.assertTrue(all(row["failure_rate"] == 0 for row in matrix))
        card = render_benchmark_card(matrix)
        self.assertIn("Simulated Benchmark Card", card)
        self.assertIn("| 16 |", card)

    def test_optional_adapters_never_make_network_calls(self):
        statuses = [adapter.health() for adapter in comparison_adapter_set()]
        self.assertTrue(all(status["network_called"] is False for status in statuses))

    def test_fastapi_stt_and_orchestrator_endpoints(self):
        stt_client = TestClient(create_app("stt"))
        self.assertEqual(stt_client.get("/health").status_code, 200)
        stt = stt_client.post("/v1/transcriptions", json={"audio_id": "fixture-1", "language": "tr"})
        self.assertEqual(stt.status_code, 200)
        self.assertEqual(len(stt.json()["segments"]), 2)

        orchestrator_client = TestClient(create_app("orchestrator"))
        response = orchestrator_client.post(
            "/v1/run", json={"request_id": "api-1", "audio_id": "fixture-1", "task": "summary"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])

    def test_fastapi_rejects_malformed_or_invalid_requests(self):
        client = TestClient(create_app("stt"))
        self.assertEqual(client.post("/v1/transcriptions", json={"audio_id": ""}).status_code, 422)
        with self.assertRaises(ServiceRequestError):
            InferenceOrchestrator().run(OrchestrationRequest("bad", "fixture", task="unsupported"))


if __name__ == "__main__":
    unittest.main()
