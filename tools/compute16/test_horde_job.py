import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("16_horde_job.py")
spec = importlib.util.spec_from_file_location("horde_smoke", SCRIPT)
horde = importlib.util.module_from_spec(spec)
spec.loader.exec_module(horde)


class HordeJobSmokeTests(unittest.TestCase):
    def test_one_preflight_and_exactly_one_submission(self):
        responses = [
            ([{"name": "synthetic-model", "count": 2}], {}),
            ({"id": "job-123", "queue_position": 0}, {}),
            ({"done": True}, {}),
            ({"done": True, "generations": [{"img": "https://images.invalid/test.png", "model": "synthetic-model", "worker_name": "worker-x", "seed": 4}]}, {}),
        ]
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(horde, "OUT", Path(directory) / "job.json"), patch.object(horde, "request", side_effect=responses) as req, patch.object(horde.time, "sleep"):
                self.assertEqual(horde.main(), 0)
                self.assertEqual(req.call_count, 4)
                posts = [c for c in req.call_args_list if len(c.args) > 1 and c.args[1] == "POST"]
                self.assertEqual(len(posts), 1)
                self.assertEqual(posts[0].args[2]["params"]["n"], 1)
                self.assertEqual(posts[0].args[2]["params"]["width"], 512)

    def test_no_active_workers_means_no_job_is_submitted(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(horde, "OUT", Path(directory) / "job.json"), patch.object(horde, "request", return_value=([], {})) as req:
                self.assertEqual(horde.main(), 1)
                self.assertEqual(req.call_count, 1)
                self.assertFalse(__import__("json").loads((Path(directory) / "job.json").read_text())["job_submitted"])


if __name__ == "__main__":
    unittest.main()
