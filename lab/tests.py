from time import sleep

from django.test import Client, SimpleTestCase

from .audio import compare, decode, demo_wave
from .evaluate import metrics


class ComparisonTests(SimpleTestCase):
    def test_demo_is_real_audio_and_identical_profiles_score_one(self):
        clip = demo_wave("a")
        result = compare(clip, clip)
        self.assertEqual(result["similarity"], 1)
        self.assertAlmostEqual(result["a"]["duration"], 3)

    def test_invalid_audio(self):
        with self.assertRaises(ValueError):
            decode(b"not a wav")

    def test_job_completion_and_session_isolation(self):
        client = Client()
        self.assertEqual(client.get("/").status_code, 200)
        start = client.post("/comparisons/", {"mode": "demo"})
        self.assertEqual(start.status_code, 202)
        url = start.json()["url"]
        self.assertEqual(Client().get(url).status_code, 404)
        for _ in range(100):
            state = client.get(url).json()
            if state["state"] == "ready":
                self.assertIsNotNone(state["report"]["similarity"])
                break
            self.assertIn(state["state"], {"queued", "processing"})
            sleep(0.025)
        else:
            self.fail("The comparison did not finish.")

    def test_metrics_use_each_class_denominator(self):
        report = metrics([(0.95, True), (0.3, True), (0.1, False), (None, True)], 0.5)
        self.assertEqual(report["false_match_rate"], 0)
        self.assertEqual(report["false_non_match_rate"], 0.5)
        self.assertEqual(report["inconclusive_pairs"], 1)
