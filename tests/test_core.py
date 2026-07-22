import unittest

from gx10_lab.core import Node, memory_budget, run_matrix, run_mock_load
from gx10_lab.adapters import comparison_adapter_set


class CoreTests(unittest.TestCase):
    def test_budget_respects_reserve(self):
        result = memory_budget(Node("n1", 128), 100)
        self.assertTrue(result["within_budget"])
        self.assertEqual(result["available_for_services_gb"], 112)

    def test_load_is_deterministic_and_has_required_metrics(self):
        first = run_mock_load(12)
        self.assertEqual(first, run_mock_load(12))
        self.assertIn("p95", first["latency_ms"])
        self.assertGreater(first["json_validity_rate"], 0)

    def test_matrix_has_requested_levels(self):
        self.assertEqual([row["concurrency"] for row in run_matrix()], [1, 2, 4, 8, 12, 16])

    def test_adapters_are_boundaries_without_network_calls(self):
        statuses = [adapter.health() for adapter in comparison_adapter_set()]
        self.assertTrue(all(status["network_called"] is False for status in statuses))


if __name__ == "__main__":
    unittest.main()
