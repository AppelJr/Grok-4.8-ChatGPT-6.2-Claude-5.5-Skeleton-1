import copy
import unittest

from Models.model_lifecycle import build_release_candidate
from Models.waste_management import TokenUsage, WasteManager


class ModelLifecycleTests(unittest.TestCase):
    def test_release_manifest_keeps_roles_and_blocks_missing_catalog_models(self):
        catalog = {
            "observed_at": "2026-12-05T00:00:00Z",
            "providers": {"openai": {"status": "PASS"}},
            "models": [
                {
                    "provider": "openai",
                    "id": "gpt-6-luna",
                    "lifecycle": "active",
                    "max_input_tokens": None,
                    "max_output_tokens": None,
                    "parameter_count": None,
                    "metadata_source": "test fixture",
                    "documentation": {},
                },
                {
                    "provider": "openai",
                    "id": "gpt-6.1-terra",
                    "lifecycle": "active",
                    "max_input_tokens": None,
                    "max_output_tokens": None,
                    "parameter_count": None,
                    "metadata_source": "test fixture",
                    "documentation": {},
                },
            ],
        }
        manifest = build_release_candidate(catalog, "6.2")
        self.assertEqual(manifest["release_version"], "6.2")
        self.assertEqual(manifest["roles"]["luna"]["api_model_id"], "gpt-6-luna")
        self.assertEqual(manifest["roles"]["terra"]["api_model_id"], "gpt-6.1-terra")
        self.assertEqual(manifest["promotion"], "BLOCKED")
        self.assertIsNone(manifest["roles"]["luna"]["parameter_count"])

    def test_deprecated_model_is_not_selected(self):
        catalog = {
            "observed_at": "2026-12-05T00:00:00Z",
            "providers": {},
            "models": [{
                "provider": "openai",
                "id": "gpt-6-luna",
                "lifecycle": "deprecated",
            }],
        }
        manifest = build_release_candidate(catalog)
        self.assertIsNone(manifest["roles"]["luna"]["api_model_id"])
        self.assertIn("luna:", " ".join(manifest["blockers"]))


class WasteManagementTests(unittest.TestCase):
    def test_zero_generated_tokens_are_unreported(self):
        usage = TokenUsage(discarded_tokens=0, generated_tokens=0)
        self.assertIsNone(usage.shrink_density)
        self.assertEqual(usage.metrics()["shrink_density_status"], "UNREPORTED")

    def test_shrink_density_and_loss_prevention(self):
        events = []
        manager = WasteManager(event_sink=events.append, shrink_review_threshold=0.25)
        event = manager.record_usage(
            TokenUsage(generated_tokens=100, discarded_tokens=30, retained_tokens=70),
            session_id="session-test",
            model_role="luna",
        )
        self.assertAlmostEqual(event["metadata"]["shrink_density"], 0.30)
        self.assertEqual(event["metadata"]["loss_prevention"], "REVIEW_REQUIRED")
        self.assertNotIn("prompt", event["metadata"])

    def test_dehydrate_and_rehydrate_round_trip(self):
        events = []
        manager = WasteManager(event_sink=events.append)
        state = {"checkpoint": 7, "preferences": {"mode": "local"}}
        checkpoint = manager.dehydrate(state, session_id="s1", sequence=7, epoch=2)
        restored = manager.rehydrate(checkpoint, expected_session_id="s1", minimum_epoch=2)
        self.assertEqual(restored, state)
        self.assertEqual(events[0]["event"], "STATE_DEHYDRATED")
        self.assertEqual(events[1]["event"], "STATE_REHYDRATED")

    def test_tamper_is_rejected(self):
        manager = WasteManager()
        checkpoint = manager.dehydrate({"n": 1}, session_id="s1", sequence=1, epoch=1)
        damaged = copy.deepcopy(checkpoint)
        damaged["payload"] = "00"
        with self.assertRaises(ValueError):
            manager.rehydrate(damaged, expected_session_id="s1")

    def test_mid_session_hydration_accepts_forward_checkpoint(self):
        manager = WasteManager()
        checkpoint = manager.dehydrate({"n": 2}, session_id="s1", sequence=2, epoch=1)
        result = manager.hydrate_mid_session(
            {"n": 1}, checkpoint, session_id="s1", current_sequence=1, current_epoch=1
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["state"], {"n": 2})

    def test_mid_session_hydration_quarantines_stale_checkpoint(self):
        events = []
        manager = WasteManager(event_sink=events.append)
        checkpoint = manager.dehydrate({"n": 1}, session_id="s1", sequence=1, epoch=1)
        result = manager.hydrate_mid_session(
            {"n": 9}, checkpoint, session_id="s1", current_sequence=1, current_epoch=1
        )
        self.assertEqual(result["status"], "QUARANTINED")
        self.assertEqual(result["state"], {"n": 9})
        self.assertEqual(events[-1]["event"], "MID_SESSION_HYDRATION_QUARANTINED")


if __name__ == "__main__":
    unittest.main()
