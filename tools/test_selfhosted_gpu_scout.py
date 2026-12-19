import unittest
from unittest.mock import patch

import selfhosted_gpu_scout as scout


class PublishedEndpointDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.repo = [{"repository": "owner/project", "url": "https://github.com/owner/project"}]

    def test_accepts_explicit_custom_endpoint_and_preserves_published_port(self):
        text = "Public ComfyUI endpoint: https://gpu.testdomain.net:8188/system_stats"
        with patch.object(scout, "readme_text", return_value=text):
            found = scout.published_endpoints(self.repo)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["url"], "https://gpu.testdomain.net:8188/system_stats")
        self.assertEqual(found[0]["service_hint"], "ComfyUI")

    def test_strips_markdown_closers_from_space_links(self):
        text = "Try GPU inference: [demo](https://huggingface.co/spaces/huathedev/storybell)**"
        with patch.object(scout, "readme_text", return_value=text):
            found = scout.published_endpoints(self.repo)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["host"], "huathedev-storybell.hf.space")

    def test_rejects_bare_ip_and_unrelated_links(self):
        text = "ComfyUI demo. Visit https://192.0.2.9:8188 and https://example.net/article"
        with patch.object(scout, "readme_text", return_value=text):
            found = scout.published_endpoints(self.repo)
        self.assertEqual(found, [])

    def test_maps_published_huggingface_space_to_config_endpoint(self):
        text = "Try this GPU demo: https://huggingface.co/spaces/sample-team/manhwa-test"
        with patch.object(scout, "readme_text", return_value=text):
            found = scout.published_endpoints(self.repo)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["url"], "https://sample-team-manhwa-test.hf.space/config")
        self.assertEqual(found[0]["service_hint"], "Hugging Face Gradio Space")


if __name__ == "__main__":
    unittest.main()
