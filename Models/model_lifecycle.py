#!/usr/bin/env python3
"""Provider-document-driven model discovery and release candidate generation.

No model execution occurs here. Secrets are read only from environment variables.
Unknown provider metadata stays null; no parameter counts or limits are invented.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DOCS = {
    "openai": {
        "models": "https://developers.openai.com/api/docs/models",
        "deprecations": "https://developers.openai.com/api/docs/deprecations",
        "api": "https://platform.openai.com/docs/api-reference/models/list",
    },
    "anthropic": {
        "models": "https://platform.claude.com/docs/en/models/overview",
        "deprecations": "https://platform.claude.com/docs/en/about-claude/model-deprecations",
        "api": "https://platform.claude.com/docs/en/api/models/list",
    },
    "xai": {
        "models": "https://docs.x.ai/developers/models",
        "pricing": "https://docs.x.ai/developers/pricing",
        "api": "https://api.x.ai/docs/",
    },
}

# Stable Sovereignty roles; provider model IDs are deliberately separate.
ROLE_BINDINGS = {
    "luna": {"provider": "openai", "preferred_ids": ["gpt-6-luna"], "family_patterns": [r"^gpt-[0-9.]+-luna$"], "purpose": "efficient_high_volume", "required": True},
    "terra": {"provider": "openai", "preferred_ids": ["gpt-6.1-terra"], "family_patterns": [r"^gpt-[0-9.]+-terra$"], "purpose": "visual_reasoning_and_computer_use", "required": True},
    "sol": {"provider": "openai", "preferred_ids": ["gpt-6.2-sol"], "family_patterns": [r"^gpt-[0-9.]+-sol$"], "purpose": "general_reasoning_and_agents", "required": True},
    "astra": {"provider": "openai", "preferred_ids": ["gpt-6.2-astra"], "family_patterns": [r"^gpt-[0-9.]+-astra$"], "purpose": "highest_reasoning_and_coding", "required": True},
    "cyber_primary": {"provider": "openai", "preferred_ids": ["gpt-6-cyber"], "family_patterns": [r"^gpt-(?:6|[7-9]|[1-9][0-9]+)(?:\.[0-9]+)?-cyber$"], "purpose": "authorized_defensive_security", "required": False},
    "cyber_compat": {"provider": "openai", "preferred_ids": ["gpt-5.6-cyber"], "family_patterns": [r"^gpt-5\.[0-9]+-cyber$"], "purpose": "authorized_defensive_security_compatibility", "required": False},
    "claude_reasoning": {"provider": "anthropic", "preferred_ids": ["claude-fable-5-2", "claude-mythos-5-2"], "family_patterns": [r"^claude-fable-[0-9.]+$", r"^claude-mythos-[0-9.]+$"], "purpose": "long_horizon_reasoning", "required": False},
    "claude_review": {"provider": "anthropic", "preferred_ids": ["claude-opus-5-5", "claude-sonnet-5-5"], "family_patterns": [r"^claude-opus-[0-9.]+$", r"^claude-sonnet-[0-9.]+$"], "purpose": "review_and_coding", "required": True},
    "claude_high_volume": {"provider": "anthropic", "preferred_ids": ["claude-haiku-5-5"], "family_patterns": [r"^claude-haiku-[0-9.]+$"], "purpose": "high_volume_classification_and_extraction", "required": False},
    "claude_cyber": {"provider": "anthropic", "preferred_ids": ["claude-mythos-5-2"], "family_patterns": [r"^claude-mythos-[0-9.]+$"], "purpose": "verified_defensive_security", "required": False},
    "xai_primary": {"provider": "xai", "preferred_ids": ["grok-4.7"], "family_patterns": [r"^grok-[0-9]+(?:\.[0-9]+)?$"], "purpose": "xai_daily_reasoning", "required": False},
    "xai_multi_agent": {"provider": "xai", "preferred_ids": ["grok-4.20-multi-agent-0309"], "family_patterns": [r"^grok-4\.20-multi-agent-[0-9]+$"], "purpose": "xai_multi_agent_reasoning", "required": False},
}

# Explicit provider-documented replacement relationships only.
DOCUMENTED_REPLACEMENTS = {
    "openai": {
        "gpt-5": "gpt-6.2-sol",
        "gpt-5-mini": "gpt-6.1-terra",
        "gpt-5-nano": "gpt-6-luna",
        "gpt-5-pro": "gpt-6.2-sol",
        "o3": "gpt-6.2-sol",
        "gpt-5.3-codex": "gpt-6.2-sol",
        "gpt-5.4-nano": "gpt-6-luna",
        "gpt-5.1": "gpt-6.2-sol",
    },
    "anthropic": {
        "claude-opus-4-5-20251101": "claude-opus-5-5",
        "claude-sonnet-4-5-20250929": "claude-sonnet-5-5",
        "claude-opus-4-1-20250805": "claude-opus-4-8",
        "claude-sonnet-4-20250514": "claude-sonnet-5-5",
        "claude-opus-4-20250514": "claude-opus-4-8",
    },
    "xai": {},
}

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

def _request_json(url: str, headers: dict[str, str], timeout: int = 15) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"Accept": "application/json", **headers})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status} from provider catalog")
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Provider returned a non-object JSON response")
    return payload

def _items(payload: dict[str, Any]) -> list[dict[str, Any]]:
    for key in ("data", "models", "language_models"):
        value = payload.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
    return []

def _openai_catalog() -> list[dict[str, Any]]:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY is not configured")
    payload = _request_json("https://api.openai.com/v1/models", {"Authorization": f"Bearer {key}"})
    output = []
    for item in _items(payload):
        model_id = item.get("id")
        if not isinstance(model_id, str):
            continue
        shutdown_date = item.get("shutdown_date")
        lifecycle = "active"
        if shutdown_date:
            try:
                shutdown = datetime.fromisoformat(str(shutdown_date).replace("Z", "+00:00"))
                if shutdown.tzinfo is None:
                    shutdown = shutdown.replace(tzinfo=timezone.utc)
                lifecycle = "retired" if shutdown <= datetime.now(timezone.utc) else "deprecated"
            except ValueError:
                lifecycle = "unknown"
        spec = OPENAI_DOC_SPECS.get(model_id)
        if spec is None and _is_role_candidate("openai", model_id):
            try:
                spec = _fetch_model_doc_spec("openai", model_id)
                OPENAI_DOC_SPECS[model_id] = spec
            except Exception:
                spec = {}
        spec = spec or {}
        output.append({
            "provider": "openai",
            "id": model_id,
            "display_name": model_id,
            "created_at": item.get("created"),
            "lifecycle": lifecycle,
            "shutdown_date": shutdown_date,
            "max_input_tokens": spec.get("max_input_tokens"),
            "context_window_tokens": spec.get("context_window_tokens"),
            "max_output_tokens": spec.get("max_output_tokens"),
            "input_price_per_million": spec.get("input_price_per_million"),
            "output_price_per_million": spec.get("output_price_per_million"),
            "zdr_requirement": spec.get("zdr_requirement"),
            "parameter_count": spec.get("parameter_count"),
            "parameter_count_status": spec.get("parameter_count_status", "NOT_PUBLISHED"),
            "modalities": item.get("modalities"),
            "pricing": {
                "input_per_million": spec.get("input_price_per_million"),
                "cached_input_per_million": spec.get("cached_input_price_per_million"),
                "output_per_million": spec.get("output_price_per_million"),
                "cache_write_30m_per_million": spec.get("cache_write_30m_per_million"),
                "cache_write_12h_per_million": spec.get("cache_write_12h_per_million"),
                "long_context": spec.get("long_context"),
            } if spec else None,
            "replacement_id": DOCUMENTED_REPLACEMENTS["openai"].get(model_id),
            "documentation": spec.get("documentation", {"model_page": f"{DOCS['openai']['models']}/{model_id}"}),
            "metadata_source": "OpenAI Models API plus official model specification",
        })
    return output

ANTHROPIC_DOC_SPECS = {
    "claude-fable-5-2": {"input_price_per_million": 8.00, "output_price_per_million": 40.00, "cached_input_price_per_million": 0.20},
    "claude-mythos-5-2": {"input_price_per_million": 8.00, "output_price_per_million": 40.00, "cached_input_price_per_million": 0.20},
    "claude-opus-5-5": {"input_price_per_million": 4.00, "output_price_per_million": 20.00, "cached_input_price_per_million": 0.40},
    "claude-sonnet-5-5": {"input_price_per_million": 2.00, "output_price_per_million": 10.00, "cached_input_price_per_million": 0.20},
    "claude-haiku-5-5": {"input_price_per_million": 0.10, "output_price_per_million": 0.50, "cached_input_price_per_million": 0.01},
}

def _anthropic_catalog() -> list[dict[str, Any]]:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not configured")
    headers = {"x-api-key": key, "anthropic-version": os.getenv("ANTHROPIC_API_VERSION", "2026-10-21")}
    url = "https://api.anthropic.com/v1/models?limit=1000&lifecycle=active%2Cdeprecated%2Cretired"
    output: list[dict[str, Any]] = []
    while url:
        payload = _request_json(url, headers)
        for item in _items(payload):
            model_id = item.get("id")
            if not isinstance(model_id, str):
                continue
            pricing = ANTHROPIC_DOC_SPECS.get(model_id)
            if pricing is None and _is_role_candidate("anthropic", model_id):
                try:
                    pricing = _fetch_model_doc_spec("anthropic", model_id)
                    ANTHROPIC_DOC_SPECS[model_id] = pricing
                except Exception:
                    pricing = None
            output.append({
                "provider": "anthropic",
                "id": model_id,
                "display_name": item.get("display_name"),
                "created_at": item.get("created_at"),
                "lifecycle": item.get("lifecycle", "unknown"),
                "deprecated_at": item.get("deprecated_at"),
                "retirement_date": item.get("retires_at"),
                "max_input_tokens": item.get("max_input_tokens"),
                "context_window_tokens": item.get("max_input_tokens"),
                "max_output_tokens": item.get("max_tokens"),
                "parameter_count": pricing.get("parameter_count") if pricing else None,
                "parameter_count_status": pricing.get("parameter_count_status", "NOT_PUBLISHED") if pricing else "NOT_PUBLISHED",
                "modalities": item.get("capabilities"),
                "pricing": pricing,
                "input_price_per_million": pricing.get("input_price_per_million") if pricing else None,
                "cached_input_price_per_million": pricing.get("cached_input_price_per_million") if pricing else None,
                "output_price_per_million": pricing.get("output_price_per_million") if pricing else None,
                "replacement_id": DOCUMENTED_REPLACEMENTS["anthropic"].get(model_id),
                "documentation": pricing.get("documentation", {"model_page": f"https://platform.claude.com/docs/en/models/{model_id.removeprefix('claude-')}/overview"}) if pricing else DOCS["anthropic"],
                "metadata_source": "Anthropic Models API",
            })
        if payload.get("has_more") and payload.get("last_id"):
            url = "https://api.anthropic.com/v1/models?" + urllib.parse.urlencode({
                "limit": 1000, "lifecycle": "active,deprecated,retired", "after_id": payload["last_id"]
            })
        else:
            url = ""
    return output

XAI_DOC_SPECS = {
    "grok-4.7": {
        "context_window_tokens": 500000,
        "input_price_per_million": 2.00,
        "cached_input_price_per_million": 0.50,
        "output_price_per_million": 6.00,
    },
    "grok-4.20-multi-agent-0309": {
        "context_window_tokens": 1000000,
        "input_price_per_million": 1.25,
        "cached_input_price_per_million": 0.20,
        "output_price_per_million": 2.50,
    },
}

def _xai_catalog() -> list[dict[str, Any]]:
    key = os.getenv("XAI_API_KEY")
    if not key:
        raise RuntimeError("XAI_API_KEY is not configured")
    headers = {"Authorization": f"Bearer {key}"}
    # The authenticated model catalog is used for account availability.
    # Public model documentation supplies published context and pricing data.
    payload = _request_json("https://api.x.ai/v1/models", headers)
    output = []
    for item in _items(payload):
        model_id = item.get("id") or item.get("name")
        if not isinstance(model_id, str):
            continue
        spec = XAI_DOC_SPECS.get(model_id)
        if spec is None and _is_role_candidate("xai", model_id):
            try:
                spec = _fetch_model_doc_spec("xai", model_id)
                XAI_DOC_SPECS[model_id] = spec
            except Exception:
                spec = {}
        spec = spec or {}
        output.append({
            "provider": "xai",
            "id": model_id,
            "display_name": item.get("name") or model_id,
            "created_at": item.get("created_at") or item.get("created"),
            "lifecycle": item.get("lifecycle", "active"),
            "lifecycle_source": "listed as available to the authenticated API key; retirement dates are not exposed by this catalog",
            "shutdown_date": item.get("shutdown_date"),
            "max_input_tokens": spec.get("max_input_tokens"),
            "context_window_tokens": spec.get("context_window_tokens"),
            "max_output_tokens": item.get("max_output_tokens") or spec.get("max_output_tokens"),
            "parameter_count": spec.get("parameter_count"),
            "parameter_count_status": spec.get("parameter_count_status", "NOT_PUBLISHED"),
            "modalities": item.get("modalities"),
            "pricing": {
                "input_per_million": spec.get("input_price_per_million"),
                "cached_input_per_million": spec.get("cached_input_price_per_million"),
                "output_per_million": spec.get("output_price_per_million"),
            } if spec else None,
            "aliases": item.get("aliases"),
            "replacement_id": None,
            "documentation": spec.get("documentation", {"model_page": f"https://docs.x.ai/developers/models/{model_id}"}),
            "metadata_source": "xAI authenticated model catalog plus official model/pricing documentation",
        })
    return output

OPENAI_DOC_SPECS = {
    "gpt-6-luna": {"context_window_tokens": 1050000, "max_output_tokens": 128000, "input_price_per_million": 0.10, "cached_input_price_per_million": 0.01, "output_price_per_million": 0.50},
    "gpt-6.1-terra": {"context_window_tokens": 1050000, "max_output_tokens": 128000, "input_price_per_million": 1.00, "cached_input_price_per_million": 0.05, "output_price_per_million": 5.00},
    "gpt-6.2-sol": {"context_window_tokens": 1050000, "max_input_tokens": 922000, "max_output_tokens": 128000, "input_price_per_million": 2.00, "cached_input_price_per_million": 0.10, "output_price_per_million": 10.00},
    "gpt-6.2-astra": {"context_window_tokens": 1050000, "max_input_tokens": 922000, "max_output_tokens": 128000, "input_price_per_million": 8.00, "cached_input_price_per_million": 0.40, "output_price_per_million": 40.00},
    "gpt-6-cyber": {
        "context_window_tokens": 1050000,
        "max_output_tokens": 128000,
        "input_price_per_million": 20.00,
        "cached_input_price_per_million": 2.00,
        "output_price_per_million": 100.00,
        "cache_write_30m_per_million": 25.00,
        "cache_write_12h_per_million": 50.00,
        "long_context": {
            "threshold_input_tokens": 272000,
            "input_price_per_million": 40.00,
            "cached_input_price_per_million": 4.00,
            "output_price_per_million": 150.00,
            "cache_write_30m_per_million": 50.00,
            "cache_write_12h_per_million": 100.00,
        },
        "zdr_requirement": "Privacy Standard Program approval required for Zero Data Retention",
    },
    "gpt-5.6-cyber": {"context_window_tokens": 400000, "max_output_tokens": 128000, "input_price_per_million": 12.50, "cached_input_price_per_million": 1.25, "output_price_per_million": 75.00},
}

def _fetch_documented_replacements(provider: str) -> dict[str, str]:
    """Read explicit replacement rows from official provider Markdown docs."""
    if provider == "openai":
        url = "https://developers.openai.com/api/docs/deprecations.md"
    elif provider == "anthropic":
        url = "https://platform.claude.com/docs/en/about-claude/model-deprecations.md"
    else:
        return {}
    request = urllib.request.Request(url, headers={"Accept": "text/markdown,text/plain", "User-Agent": "Sovereignty-Model-Lifecycle/6.2"})
    with urllib.request.urlopen(request, timeout=12) as response:
        document = response.read().decode("utf-8", errors="replace")
    lines = document.splitlines()
    replacements: dict[str, str] = {}
    header: list[str] | None = None
    for line in lines:
        if "|" not in line:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        normalized = [re.sub(r"[*_ ]", "", cell).lower() for cell in cells]
        if any("recommendedreplacement" in cell for cell in normalized) and (
            any("affectedmodel" in cell or "deprecatedmodel" in cell for cell in normalized)
        ):
            header = normalized
            continue
        if not header or len(cells) != len(header) or all(set(cell) <= {"-", ":", " "} for cell in cells):
            continue
        source_index = next((i for i, cell in enumerate(header) if "affectedmodel" in cell or "deprecatedmodel" in cell), None)
        target_index = next((i for i, cell in enumerate(header) if "recommendedreplacement" in cell), None)
        if source_index is None or target_index is None:
            continue
        sources = re.findall(r"`([^`]+)`", cells[source_index])
        targets = re.findall(r"`([^`]+)`", cells[target_index])
        if not sources or not targets:
            continue
        target = targets[0]
        for source_id in sources:
            replacements[source_id] = target
    return replacements

def _is_role_candidate(provider: str, model_id: str) -> bool:
    if re.search(r"-20\d{2}", model_id):
        return False
    return any(
        binding["provider"] == provider
        and any(re.fullmatch(pattern, model_id) for pattern in binding.get("family_patterns", []))
        for binding in ROLE_BINDINGS.values()
    )

def _token_value(document: str, labels: tuple[str, ...]) -> int | None:
    for label in labels:
        match = re.search(
            rf"(?:^|\n)\s*(?:#+\s*)?{label}\s*(?:\n|:)\s*([0-9][0-9,]*(?:\.[0-9]+)?\s*[KMB]?)",
            document,
            flags=re.IGNORECASE,
        )
        if not match:
            continue
        raw = match.group(1).replace(",", "").replace(" ", "").upper()
        multiplier = 1
        if raw.endswith("K"):
            multiplier, raw = 1000, raw[:-1]
        elif raw.endswith("M"):
            multiplier, raw = 1000000, raw[:-1]
        elif raw.endswith("B"):
            multiplier, raw = 1000000000, raw[:-1]
        return int(float(raw) * multiplier)
    return None

def _price_value(document: str, labels: tuple[str, ...]) -> float | None:
    for label in labels:
        match = re.search(
            rf"(?:^|\n)\s*(?:#+\s*)?{label}\s*(?:\n|:)\s*(?:From\s+)?\$([0-9]+(?:\.[0-9]+)?)",
            document,
            flags=re.IGNORECASE,
        )
        if match:
            return float(match.group(1))
    return None

def _fetch_model_doc_spec(provider: str, model_id: str) -> dict[str, Any]:
    if provider == "openai":
        url = f"{DOCS['openai']['models']}/{urllib.parse.quote(model_id)}.md"
    elif provider == "anthropic":
        slug = model_id.removeprefix("claude-")
        url = f"https://platform.claude.com/docs/en/models/{urllib.parse.quote(slug)}/overview.md"
    elif provider == "xai":
        url = f"https://docs.x.ai/developers/models/{urllib.parse.quote(model_id)}"
    else:
        raise ValueError("unsupported provider documentation source")
    request = urllib.request.Request(
        url,
        headers={"Accept": "text/markdown,text/plain", "User-Agent": "Sovereignty-Model-Lifecycle/6.2"},
    )
    with urllib.request.urlopen(request, timeout=12) as response:
        document = response.read().decode("utf-8", errors="replace")
    spec = {
        "max_input_tokens": _token_value(document, ("max input(?: tokens)?",)),
        "context_window_tokens": _token_value(document, ("context window",)),
        "max_output_tokens": _token_value(document, ("max output(?: tokens)?",)),
        "input_price_per_million": _price_value(document, ("input pricing", "input")),
        "cached_input_price_per_million": _price_value(document, ("cached input",)),
        "output_price_per_million": _price_value(document, ("output pricing", "output")),
        "parameter_count": _token_value(document, ("parameter count", "number of parameters")),
        "parameter_count_status": "PUBLISHED" if _token_value(document, ("parameter count", "number of parameters")) is not None else "NOT_PUBLISHED",
        "documentation": {"model_page": url},
        "metadata_source": f"{provider} official model documentation",
    }
    if spec["context_window_tokens"] is None and spec["max_input_tokens"] is None:
        raise ValueError("provider model documentation did not publish token limits")
    return spec

PROVIDERS = {
    "openai": _openai_catalog,
    "anthropic": _anthropic_catalog,
    "xai": _xai_catalog,
}

def discover() -> dict[str, Any]:
    catalogs: dict[str, Any] = {}
    all_models: list[dict[str, Any]] = []
    documentation_status: dict[str, Any] = {}
    for provider in ("openai", "anthropic"):
        try:
            discovered_replacements = _fetch_documented_replacements(provider)
            DOCUMENTED_REPLACEMENTS[provider].update(discovered_replacements)
            documentation_status[provider] = {"status": "PASS", "replacement_rows": len(discovered_replacements)}
        except Exception as exc:
            documentation_status[provider] = {"status": "STALE_OR_UNAVAILABLE", "error_type": type(exc).__name__}
    for provider, fetcher in PROVIDERS.items():
        started = time.monotonic()
        try:
            models = fetcher()
            catalogs[provider] = {"status": "PASS", "count": len(models), "elapsed_ms": round((time.monotonic()-started)*1000)}
            all_models.extend(models)
        except Exception as exc:
            catalogs[provider] = {"status": "BLOCKED", "count": 0, "error_type": type(exc).__name__, "detail": str(exc)}
    return {"schema": "sovereignty.model-catalog.v1", "observed_at": utc_now(), "providers": catalogs, "documentation": documentation_status, "models": all_models}

def build_release_candidate(catalog: dict[str, Any], release_version: str = "6.2") -> dict[str, Any]:
    by_provider_id = {(m.get("provider"), m.get("id")): m for m in catalog.get("models", [])}
    roles: dict[str, Any] = {}
    blockers: list[str] = []
    documentation_status = catalog.get("documentation", {})
    for provider in ("openai", "anthropic"):
        if documentation_status.get(provider, {}).get("status") != "PASS":
            blockers.append(f"{provider}: official deprecation documentation was not refreshed")

    for role, binding in ROLE_BINDINGS.items():
        provider = binding["provider"]
        selected = None
        # Prefer the newest provider-listed active model in the same documented role family.
        # The provider catalog's creation date is the ordering signal; no version is guessed.
        for pattern in binding.get("family_patterns", []):
            family = [
                model for model in catalog.get("models", [])
                if model.get("provider") == provider
                and isinstance(model.get("id"), str)
                and re.fullmatch(pattern, model["id"])
                and model.get("lifecycle") == "active"
            ]
            if family:
                family.sort(key=lambda model: str(model.get("created_at") or ""), reverse=True)
                selected = family[0]
                break
        if selected is None:
            for model_id in binding["preferred_ids"]:
                candidate = by_provider_id.get((provider, model_id))
                if candidate and candidate.get("lifecycle") == "active":
                    selected = candidate
                    break
                if candidate and candidate.get("replacement_id"):
                    replacement = by_provider_id.get((provider, candidate["replacement_id"]))
                    if replacement and replacement.get("lifecycle") == "active":
                        selected = replacement
                        break
        if selected:
            if binding.get("required", True) and (
                selected.get("context_window_tokens") is None or selected.get("max_output_tokens") is None
            ):
                blockers.append(f"{role}: official input/output token limits are not confirmed for {selected['id']}")
            roles[role] = {
                "provider": provider,
                "api_model_id": selected["id"],
                "lifecycle": selected.get("lifecycle", "unknown"),
                "max_input_tokens": selected.get("max_input_tokens"),
                "context_window_tokens": selected.get("context_window_tokens"),
                "max_output_tokens": selected.get("max_output_tokens"),
                "parameter_count": selected.get("parameter_count"),
                "parameter_count_status": selected.get("parameter_count_status", "NOT_PUBLISHED"),
                "metadata_source": selected.get("metadata_source"),
                "lifecycle_source": selected.get("lifecycle_source"),
                "pricing": selected.get("pricing"),
                "input_price_per_million": selected.get("input_price_per_million"),
                "cached_input_price_per_million": selected.get("cached_input_price_per_million"),
                "output_price_per_million": selected.get("output_price_per_million"),
                "zdr_requirement": selected.get("zdr_requirement"),
                "documentation": selected.get("documentation"),
            }
        else:
            message = f"{role}: preferred model not confirmed active in provider catalog"
            if binding.get("required", True):
                blockers.append(message)
                roles[role] = {"provider": provider, "api_model_id": None, "status": "UNRESOLVED"}
            else:
                roles[role] = {"provider": provider, "api_model_id": None, "status": "UNRESOLVED_OPTIONAL", "warning": message}
    body = {
        "schema": "sovereignty.release-model-manifest.v1",
        "release_version": release_version,
        "generated_at": utc_now(),
        "source_catalog_observed_at": catalog.get("observed_at"),
        "roles": roles,
        "provider_status": catalog.get("providers", {}),
        "documentation_status": catalog.get("documentation", {}),
        "promotion": "BLOCKED" if blockers else "CANDIDATE_ONLY",
        "blockers": blockers,
        "warnings": [
            f"{role}: optional compatibility model is not active"
            for role, value in roles.items()
            if value.get("status") == "UNRESOLVED_OPTIONAL"
        ],
        "invariants": {
            "no_automatic_production_promotion": True,
            "no_unverified_replacement": True,
            "provider_model_ids_are_canonical": True,
            "parameter_count_is_null_when_not_published": True,
        },
    }
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    body["manifest_sha256"] = hashlib.sha256(canonical).hexdigest()
    return body

def apply_release_manifest(registry: dict[str, dict[str, Any]], manifest_path: str, *,
                           accepted: bool = False, retention_accepted: bool = False,
                           expected_version: str = "6.2") -> dict[str, Any]:
    """Apply a hash-verified manifest after an explicit owner acceptance flag.

    This flag is not a signed GateOne receipt; production GateOne signature
    verification remains an external authorization boundary.
    """
    if not accepted:
        return {"status": "AWAITING_GATEONE_ACCEPTANCE", "applied": False}
    if not manifest_path:
        raise ValueError("SOVEREIGN_MODEL_MANIFEST path is required")
    document = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    manifest = document.get("release_candidate", document)
    if not isinstance(manifest, dict):
        raise ValueError("release candidate manifest is malformed")
    digest = manifest.get("manifest_sha256")
    unsigned = {key: value for key, value in manifest.items() if key != "manifest_sha256"}
    expected_digest = hashlib.sha256(
        json.dumps(unsigned, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if not digest or digest != expected_digest:
        raise ValueError("release manifest hash verification failed")
    if manifest.get("release_version") != expected_version:
        raise ValueError("release manifest version mismatch")
    if manifest.get("promotion") == "BLOCKED" or manifest.get("blockers"):
        raise ValueError("blocked release manifest cannot be applied")
    documentation_status = manifest.get("documentation_status", {})
    for provider in ("openai", "anthropic"):
        if documentation_status.get(provider, {}).get("status") != "PASS":
            raise ValueError(f"{provider} deprecation documentation is stale or unverified")

    roles = manifest.get("roles", {})
    for role, binding in ROLE_BINDINGS.items():
        if not binding.get("required", True):
            continue
        value = roles.get(role, {})
        if not value.get("api_model_id") or value.get("lifecycle") != "active":
            raise ValueError(f"required role {role} is not confirmed active")
        if value.get("context_window_tokens") is None or value.get("max_output_tokens") is None:
            raise ValueError(f"required role {role} lacks official context/output token limits")

    role_targets = {
        "luna": "GPT-6-Luna",
        "terra": "GPT-6.1-Terra",
        "sol": "GPT-6.2-Sol",
        "astra": "GPT-6.2-Astra",
        "cyber_primary": "GPT-6-Cyber",
        "cyber_compat": "GPT-5.6-Cyber",
        "claude_cyber": "Claude-Mythos-5.2",
        "claude_high_volume": "Claude-Haiku-5.5",
        "xai_primary": "Grok-4.7",
        "xai_multi_agent": "Grok-4.20-Multi-Agent",
    }
    applied: list[str] = []
    disabled: list[str] = []
    for role, value in roles.items():
        if role == "claude_reasoning":
            model_id = value.get("api_model_id")
            target = "Claude-Mythos-5.2" if model_id and "mythos" in model_id else "Claude-Fable-5.2"
        elif role == "claude_review":
            model_id = value.get("api_model_id")
            target = "Claude-Sonnet-5.5" if model_id and "sonnet" in model_id else "Claude-Opus-5.5"
        else:
            target = role_targets.get(role)
        if not target or target not in registry:
            continue
        model_id = value.get("api_model_id")
        if not model_id or value.get("status", "").startswith("UNRESOLVED"):
            if role in {"cyber_primary", "cyber_compat", "claude_reasoning", "claude_cyber", "claude_high_volume", "xai_primary", "xai_multi_agent"}:
                registry[target]["enabled"] = False
                registry[target]["catalog_verified"] = False
                registry[target]["execution_status"] = "not_available_in_verified_catalog"
                disabled.append(target)
                continue
            raise ValueError(f"required role {role} is unresolved")
        if value.get("lifecycle") != "active":
            raise ValueError(f"role {role} is not confirmed active")
        entry = registry[target]
        if target in {"Claude-Fable-5.2", "Claude-Mythos-5.2"} and not retention_accepted:
            entry["enabled"] = False
            entry["data_retention_accepted"] = False
            entry["execution_status"] = "blocked_by_provider_retention_policy"
            disabled.append(target)
            continue
        entry["api_model_id"] = model_id
        entry["context_window_tokens"] = value.get("context_window_tokens")
        entry["max_input_tokens"] = value.get("max_input_tokens")
        entry["max_output_tokens"] = value.get("max_output_tokens")
        entry["zdr_requirement"] = value.get("zdr_requirement")
        entry["enabled"] = True
        entry["catalog_verified"] = True
        if target in {"Claude-Fable-5.2", "Claude-Mythos-5.2"}:
            entry["data_retention_accepted"] = True
        entry["execution_status"] = "catalog_verified_adapter_still_required"
        entry["catalog_manifest_sha256"] = digest
        applied.append(target)
    return {
        "status": "APPLIED_IN_MEMORY",
        "applied": sorted(set(applied)),
        "disabled_optional": sorted(set(disabled)),
        "manifest_sha256": digest,
        "release_version": expected_version,
        "anthropic_retention_accepted": retention_accepted,
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release-version", default="6.2")
    parser.add_argument("--output", default="release/model-catalog-v6.2.json")
    parser.add_argument("--stdout", action="store_true")
    args = parser.parse_args()
    catalog = discover()
    manifest = build_release_candidate(catalog, args.release_version)
    rendered = json.dumps({"catalog": catalog, "release_candidate": manifest}, indent=2, sort_keys=True)
    if args.stdout:
        print(rendered)
    else:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered + "\n", encoding="utf-8")
        print(json.dumps({"output": str(output), "promotion": manifest["promotion"], "blockers": manifest["blockers"]}, indent=2))
    return 0 if manifest["promotion"] != "BLOCKED" else 2

if __name__ == "__main__":
    raise SystemExit(main())
