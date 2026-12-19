import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import live_gpu_scouter as scout


class LiveGpuScouterTests(unittest.TestCase):
    def test_only_accepts_https_hostname_urls(self):
        self.assertEqual(scout.validate_url("https://gpu.example.net/status").hostname, "gpu.example.net")
        for url in ("http://gpu.example.net", "https://127.0.0.1/status", "https://[::1]/", "https://user:pw@gpu.example.net"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                scout.validate_url(url)

    def test_retry_after_seconds_and_http_date(self):
        self.assertEqual(scout.retry_delay("4"), 4.0)
        self.assertIsNone(scout.retry_delay("not-a-delay"))

    def test_http_status_never_equates_generic_success_with_gpu_capacity(self):
        state, evidence = scout.classify_http(200, b"{\"ok\": true}", "application/json", "published GPU service endpoint")
        self.assertEqual(state, "reachable_json")
        self.assertFalse(evidence)

    def test_comfyui_telemetry_requires_gpu_indicators(self):
        state, evidence = scout.classify_http(200, b"{\"devices\": [{\"name\": \"GPU\"}]}", "application/json", "ComfyUI")
        self.assertEqual(state, "reachable_comfyui_gpu_telemetry")
        self.assertTrue(evidence)

    def test_access_denied_is_still_reachability(self):
        state, _ = scout.classify_http(403, b"", "text/html", "ComfyUI")
        self.assertEqual(state, "reachable_auth_or_access_denied")


if __name__ == "__main__":
    unittest.main()
