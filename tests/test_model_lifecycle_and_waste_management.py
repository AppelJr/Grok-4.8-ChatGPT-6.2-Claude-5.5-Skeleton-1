import copy
import hashlib
import json
import unittest
from tempfile import TemporaryDirectory

from Models.model_lifecycle import (
    _price_value,
    _token_value,
    apply_release_manifest,
    build_release_candidate,
)
from Models.waste_management import TokenUsage, WasteManager
from Models.Chain_of_command import MODEL_REGISTRY, ChainOfCommandRouter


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

    def test_new_active_role_family_model_is_resolved_dynamically(self):
        catalog = {
            "observed_at": "2026-12-05T00:00:00Z",
            "providers": {"openai": {"status": "PASS"}},
            "models": [
                {
                    "provider": "openai",
                    "id": "gpt-6-luna",
                    "created_at": 1800000000,
                    "lifecycle": "active",
                    "max_input_tokens": None,
                    "context_window_tokens": 1050000,
                    "max_output_tokens": 128000,
                    "parameter_count": None,
                },
                {
                    "provider": "openai",
                    "id": "gpt-6.3-luna",
                    "created_at": 1805000000,
                    "lifecycle": "active",
                    "max_input_tokens": None,
                    "context_window_tokens": 1200000,
                    "max_output_tokens": 160000,
                    "parameter_count": None,
                },
            ],
        }
        manifest = build_release_candidate(catalog)
        self.assertEqual(manifest["roles"]["luna"]["api_model_id"], "gpt-6.3-luna")
        self.assertEqual(manifest["roles"]["luna"]["context_window_tokens"], 1200000)

    def test_manifest_requires_gateone_acceptance_and_valid_hash(self):
        registry = copy.deepcopy(MODEL_REGISTRY)
        self.assertEqual(
            apply_release_manifest(registry, "", accepted=False)["status"],
            "AWAITING_GATEONE_ACCEPTANCE",
        )
        roles = {
            "luna": {"api_model_id": "gpt-6-luna", "lifecycle": "active", "context_window_tokens": 1050000, "max_output_tokens": 128000},
            "terra": {"api_model_id": "gpt-6.1-terra", "lifecycle": "active", "context_window_tokens": 1050000, "max_output_tokens": 128000},
            "sol": {"api_model_id": "gpt-6.2-sol", "lifecycle": "active", "context_window_tokens": 1050000, "max_output_tokens": 128000},
            "astra": {"api_model_id": "gpt-6.2-astra", "lifecycle": "active", "context_window_tokens": 1050000, "max_output_tokens": 128000},
            "cyber_primary": {"api_model_id": "gpt-6-cyber", "lifecycle": "active", "context_window_tokens": 1050000, "max_output_tokens": 128000},
            "cyber_compat": {"api_model_id": "gpt-5.6-cyber", "lifecycle": "active"},
            "claude_reasoning": {"api_model_id": "claude-fable-5-2", "lifecycle": "active", "context_window_tokens": 1000000, "max_output_tokens": 128000},
            "claude_review": {"api_model_id": "claude-opus-5-5", "lifecycle": "active", "context_window_tokens": 1000000, "max_output_tokens": 128000},
            "claude_cyber": {"api_model_id": "claude-mythos-5-2", "lifecycle": "active"},
            "claude_high_volume": {"api_model_id": "claude-haiku-5-5", "lifecycle": "active"},
            "xai_primary": {"api_model_id": "grok-4.7", "lifecycle": "active"},
        }
        body = {
            "release_version": "6.2",
            "promotion": "CANDIDATE_ONLY",
            "blockers": [],
            "documentation_status": {
                "openai": {"status": "PASS"},
                "anthropic": {"status": "PASS"},
            },
            "roles": roles,
        }
        digest = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        manifest = {**body, "manifest_sha256": digest}
        with TemporaryDirectory() as directory:
            path = directory + "/manifest.json"
            with open(path, "w", encoding="utf-8") as handle:
                json.dump({"release_candidate": manifest}, handle)
            result = apply_release_manifest(registry, path, accepted=True, retention_accepted=True)
        self.assertEqual(result["status"], "APPLIED_IN_MEMORY")
        self.assertEqual(registry["GPT-6-Luna"]["api_model_id"], "gpt-6-luna")
        self.assertTrue(registry["Claude-Mythos-5.2"]["enabled"])

    def test_provider_documentation_parser_extracts_token_and_price_specs(self):
        document = """## Context window
1.05M tokens

## Max input tokens
922,000

## Max output tokens
128K tokens

## Input pricing
$8.00 / MTok

## Cached input
$0.40 / MTok

## Output pricing
$40.00 / MTok
"""
        self.assertEqual(_token_value(document, ("context window",)), 1050000)
        self.assertEqual(_token_value(document, ("max input(?: tokens)?",)), 922000)
        self.assertEqual(_token_value(document, ("max output(?: tokens)?",)), 128000)
        self.assertEqual(_price_value(document, ("input pricing", "input")), 8.0)
        self.assertEqual(_price_value(document, ("cached input",)), 0.4)
        self.assertEqual(_price_value(document, ("output pricing", "output")), 40.0)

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


class ChainRegistryTests(unittest.TestCase):
    def test_stable_roles_and_cyber_lanes_are_registered(self):
        expected = {
            "GPT-6-Luna", "GPT-6.1-Terra", "GPT-6.2-Sol", "GPT-6.2-Astra",
            "GPT-6-Cyber", "GPT-5.6-Cyber", "Claude-Fable-5.2",
            "Claude-Mythos-5.2", "Claude-Haiku-5.5", "local-heavy-judge",
        }
        self.assertTrue(expected.issubset(MODEL_REGISTRY))

    def test_selector_returns_registered_provider_roles(self):
        registry = copy.deepcopy(MODEL_REGISTRY)
        registry["GPT-6-Cyber"]["catalog_verified"] = True
        router = ChainOfCommandRouter(registry=registry)
        self.assertEqual(router.select_model("security review", "security", 0.95), "GPT-6-Cyber")
        self.assertEqual(router.select_model("write code", "general", 0.10), "GPT-6.2-Sol")
        self.assertEqual(router.select_model("classify a high volume dataset", "general", 0.10), "GPT-6-Luna")
        self.assertEqual(router.select_model("legal review", "legal", 0.90), "GPT-6.2-Astra")
        self.assertEqual(router.select_model("medical review", "medical", 0.95), "Claude-Opus-5.5")
        registry["Claude-Fable-5.2"]["enabled"] = True
        registry["Claude-Fable-5.2"]["data_retention_accepted"] = True
        self.assertEqual(router.select_model("medical review", "medical", 0.95), "Claude-Fable-5.2")

    def test_anthropic_haiku_requires_catalog_verification(self):
        registry = copy.deepcopy(MODEL_REGISTRY)
        router = ChainOfCommandRouter(registry=registry)
        self.assertEqual(
            router.select_model("classify records", "general", 0.10, provider_preference="anthropic_haiku"),
            "Claude-Sonnet-5.5",
        )
        registry["Claude-Haiku-5.5"]["catalog_verified"] = True
        self.assertEqual(
            router.select_model("classify records", "general", 0.10, provider_preference="anthropic_haiku"),
            "Claude-Haiku-5.5",
        )

    def test_xai_routes_use_catalog_verified_api_ids(self):
        registry = copy.deepcopy(MODEL_REGISTRY)
        registry["Grok-4.7"]["catalog_verified"] = True
        registry["Grok-4.20-Multi-Agent"]["catalog_verified"] = True
        router = ChainOfCommandRouter(registry=registry)
        self.assertEqual(
            router.select_model("general request", "general", 0.10, provider_preference="xai"),
            "Grok-4.7",
        )
        self.assertEqual(
            router.select_model("research request", "general", 0.10, provider_preference="xai_multi_agent"),
            "Grok-4.20-Multi-Agent",
        )

    def test_security_council_contains_both_cyber_models(self):
        registry = copy.deepcopy(MODEL_REGISTRY)
        registry["GPT-6-Cyber"]["catalog_verified"] = True
        registry["GPT-5.6-Cyber"]["catalog_verified"] = True
        council = ChainOfCommandRouter(registry=registry).build_council("GPT-6-Cyber", "security", 0.95)
        self.assertIn("GPT-6-Cyber", council)
        self.assertIn("GPT-5.6-Cyber", council)
        self.assertIn("GPT-6.2-Astra", council)
        self.assertTrue(all(name in registry for name in council))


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

    def test_provider_usage_is_read_from_reported_counters_only(self):
        events = []
        manager = WasteManager(event_sink=events.append)
        event = manager.record_provider_usage(
            {
                "usage": {
                    "input_tokens": 120,
                    "output_tokens": 40,
                    "input_tokens_details": {"cached_tokens": 20},
                    "output_tokens_details": {"reasoning_tokens": 10},
                }
            },
            session_id="s-usage",
            model_role="terra",
            discarded_tokens=16,
            retained_tokens=144,
        )
        self.assertEqual(event["metadata"]["input_tokens"], 120)
        self.assertEqual(event["metadata"]["output_tokens"], 40)
        self.assertEqual(event["metadata"]["cached_input_tokens"], 20)
        self.assertEqual(event["metadata"]["reasoning_tokens"], 10)
        self.assertAlmostEqual(event["metadata"]["shrink_density"], 0.10)

    def test_dehydrate_and_rehydrate_round_trip(self):
        events = []
        manager = WasteManager(event_sink=events.append)
        state = {"checkpoint": 7, "preferences": {"mode": "local"}}
        checkpoint = manager.dehydrate(state, session_id="s1", sequence=7, epoch=2)
        restored = manager.rehydrate(checkpoint, expected_session_id="s1", minimum_epoch=2)
        self.assertEqual(restored, state)
        self.assertEqual(events[0]["event"], "STATE_DEHYDRATED")
        self.assertEqual(events[1]["event"], "STATE_REHYDRATED")

    def test_checkpoint_is_atomically_saved_and_loaded_locally(self):
        manager = WasteManager()
        checkpoint = manager.dehydrate({"n": 42}, session_id="s-local", sequence=3, epoch=2)
        with TemporaryDirectory() as directory:
            path = directory + "/checkpoint.json"
            digest = manager.save_checkpoint(path, checkpoint)
            loaded = manager.load_checkpoint(path)
            self.assertEqual(len(digest), 64)
            self.assertEqual(
                manager.rehydrate(loaded, expected_session_id="s-local", minimum_epoch=2),
                {"n": 42},
            )

    def test_excessive_shrink_requires_explicit_review_before_rehydration(self):
        manager = WasteManager(shrink_review_threshold=0.35)
        checkpoint = manager.dehydrate(
            {"n": 5},
            session_id="s-shrink",
            sequence=5,
            epoch=2,
            usage=TokenUsage(generated_tokens=100, discarded_tokens=60, retained_tokens=40),
        )
        self.assertEqual(checkpoint["loss_prevention"], "REVIEW_REQUIRED")
        self.assertFalse(checkpoint["eligible_for_rehydration"])
        with self.assertRaises(ValueError):
            manager.rehydrate(checkpoint, expected_session_id="s-shrink")
        approved = manager.approve_checkpoint(checkpoint, accepted=True)
        self.assertEqual(approved["loss_prevention"], "REVIEW_ACCEPTED")
        self.assertEqual(
            manager.rehydrate(approved, expected_session_id="s-shrink", minimum_epoch=2),
            {"n": 5},
        )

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
