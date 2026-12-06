#!/usr/bin/env python3
"""Numeric-only token waste management, loss prevention and local state hydration.

This module never records prompts, completions, summaries, keys, or checkpoint
contents in telemetry. Checkpoint payloads are local data; SCAR events contain
only counters, hashes, identifiers and state-transition metadata.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import tempfile
import time
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Any, Callable, Mapping

SCHEMA = "sovereignty.waste-event.v1"

def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()

def _checkpoint_digest(checkpoint: Mapping[str, Any]) -> str:
    unsigned = {key: value for key, value in checkpoint.items() if key != "checkpoint_sha256"}
    return _sha256(_canonical(unsigned))

def _nonnegative_int(name: str, value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value

@dataclass(frozen=True)
class TokenUsage:
    input_tokens: int = 0
    output_tokens: int = 0
    cached_input_tokens: int = 0
    reasoning_tokens: int = 0
    discarded_tokens: int = 0
    retained_tokens: int = 0
    hydrated_tokens: int = 0
    rehydrated_tokens: int = 0
    generated_tokens: int = 0

    def validated(self) -> "TokenUsage":
        for name, value in asdict(self).items():
            _nonnegative_int(name, value)
        return self

    @property
    def shrink_density(self) -> float | None:
        # D = discarded / generated. A zero denominator is UNREPORTED.
        if self.generated_tokens == 0:
            return None
        return self.discarded_tokens / self.generated_tokens

    @property
    def retention_ratio(self) -> float | None:
        total = self.retained_tokens + self.discarded_tokens
        if total == 0:
            return None
        return self.retained_tokens / total

    def metrics(self) -> dict[str, Any]:
        self.validated()
        density = self.shrink_density
        retention = self.retention_ratio
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cached_input_tokens": self.cached_input_tokens,
            "reasoning_tokens": self.reasoning_tokens,
            "discarded_tokens": self.discarded_tokens,
            "retained_tokens": self.retained_tokens,
            "hydrated_tokens": self.hydrated_tokens,
            "rehydrated_tokens": self.rehydrated_tokens,
            "generated_tokens": self.generated_tokens,
            "shrink_density": density,
            "shrink_density_status": "UNREPORTED" if density is None else "MEASURED",
            "retention_ratio": retention,
            "retention_ratio_status": "UNREPORTED" if retention is None else "MEASURED",
        }

class WasteManager:
    def __init__(self, event_sink: Callable[[dict[str, Any]], None] | None = None,
                 shrink_review_threshold: float = 0.35):
        if not 0.0 <= shrink_review_threshold <= 1.0:
            raise ValueError("shrink_review_threshold must be in [0, 1]")
        self.event_sink = event_sink
        self.shrink_review_threshold = shrink_review_threshold

    def _emit(self, event: str, metadata: Mapping[str, Any]) -> dict[str, Any]:
        timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        record = {
            "schema": SCHEMA,
            "event": event,
            "who": "WasteManager",
            "what": event,
            "when": timestamp,
            "where": "local_device",
            "why": "token waste accounting, loss prevention, and local state integrity",
            "how": "numeric-only accounting and SHA256 checkpoint integrity",
            "authorization": "local caller scope; no provider authority granted",
            "memory_loaded": event in {"STATE_REHYDRATED", "MID_SESSION_HYDRATED"},
            "network_accessed": False,
            "files_changed": event == "CHECKPOINT_PERSISTED",
            "result": event,
            "timestamp": timestamp,
            "metadata": dict(metadata),
        }
        forbidden = {"prompt", "completion", "response", "content", "plaintext", "summary", "api_key", "secret"}
        if forbidden.intersection(record["metadata"]):
            raise ValueError("SCAR metadata must be numeric-only or non-content identifiers")
        if self.event_sink is not None:
            self.event_sink(record)
        return record

    def record_usage(self, usage: TokenUsage, *, session_id: str, model_role: str) -> dict[str, Any]:
        if not session_id or not model_role:
            raise ValueError("session_id and model_role are required for token accounting")
        usage.validated()
        metrics = usage.metrics()
        density = metrics["shrink_density"]
        if density is None:
            loss_status = "UNREPORTED"
        elif density >= self.shrink_review_threshold:
            loss_status = "REVIEW_REQUIRED"
        else:
            loss_status = "WITHIN_POLICY"
        return self._emit("TOKEN_ACCOUNTING", {
            "session_id": session_id,
            "model_role": model_role,
            **metrics,
            "loss_prevention": loss_status,
        })

    def record_provider_usage(self, provider_payload: Mapping[str, Any], *,
                              session_id: str, model_role: str,
                              discarded_tokens: int = 0,
                              retained_tokens: int = 0,
                              hydrated_tokens: int = 0,
                              rehydrated_tokens: int = 0) -> dict[str, Any]:
        """Record only provider-supplied usage counters; never inspect content."""
        if not session_id or not model_role:
            return self._emit("TOKEN_ACCOUNTING_UNREPORTED", {
                "reason_code": "SESSION_OR_MODEL_ROLE_MISSING",
                "loss_prevention": "UNREPORTED",
            })
        usage = provider_payload.get("usage")
        if not isinstance(usage, Mapping):
            return self._emit("TOKEN_ACCOUNTING_UNREPORTED", {
                "session_id": session_id,
                "model_role": model_role,
                "reason_code": "PROVIDER_USAGE_MISSING",
                "loss_prevention": "UNREPORTED",
            })
        input_tokens = usage.get("input_tokens", usage.get("prompt_tokens"))
        output_tokens = usage.get("output_tokens", usage.get("completion_tokens"))
        if not isinstance(input_tokens, int) or isinstance(input_tokens, bool):
            return self._emit("TOKEN_ACCOUNTING_UNREPORTED", {
                "session_id": session_id,
                "model_role": model_role,
                "reason_code": "INPUT_TOKEN_COUNT_MISSING",
                "loss_prevention": "UNREPORTED",
            })
        if not isinstance(output_tokens, int) or isinstance(output_tokens, bool):
            return self._emit("TOKEN_ACCOUNTING_UNREPORTED", {
                "session_id": session_id,
                "model_role": model_role,
                "reason_code": "OUTPUT_TOKEN_COUNT_MISSING",
                "loss_prevention": "UNREPORTED",
            })
        input_details = usage.get("input_tokens_details") or usage.get("prompt_tokens_details") or {}
        output_details = usage.get("output_tokens_details") or usage.get("completion_tokens_details") or {}
        if not isinstance(input_details, Mapping):
            input_details = {}
        if not isinstance(output_details, Mapping):
            output_details = {}
        cached = usage.get("cache_read_input_tokens")
        if cached is None:
            cached = input_details.get("cached_tokens", 0)
        reasoning = output_details.get("reasoning_tokens", 0)
        if not isinstance(cached, int) or isinstance(cached, bool) or not isinstance(reasoning, int) or isinstance(reasoning, bool):
            raise ValueError("provider usage detail counters must be integers")
        return self.record_usage(
            TokenUsage(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cached_input_tokens=cached,
                reasoning_tokens=reasoning,
                discarded_tokens=discarded_tokens,
                retained_tokens=retained_tokens,
                hydrated_tokens=hydrated_tokens,
                rehydrated_tokens=rehydrated_tokens,
                generated_tokens=input_tokens + output_tokens,
            ),
            session_id=session_id,
            model_role=model_role,
        )

    def dehydrate(self, state: Mapping[str, Any], *, session_id: str,
                  sequence: int, epoch: int,
                  usage: TokenUsage | None = None,
                  model_role: str = "local_memory_compaction") -> dict[str, Any]:
        """Create a compressed, integrity-bound local checkpoint.

        The state remains local. Only checkpoint hash and counters are emitted.
        """
        _nonnegative_int("sequence", sequence)
        _nonnegative_int("epoch", epoch)
        if not session_id:
            raise ValueError("session_id is required")
        loss_status = "UNREPORTED"
        if usage is not None:
            usage_event = self.record_usage(usage, session_id=session_id, model_role=model_role)
            loss_status = usage_event["metadata"]["loss_prevention"]
        raw = _canonical(dict(state))
        compressed = gzip.compress(raw, mtime=0)
        checkpoint = {
            "schema": "sovereignty.local-checkpoint.v1",
            "session_id": session_id,
            "sequence": sequence,
            "epoch": epoch,
            "encoding": "gzip+canonical-json",
            "payload": compressed.hex(),
            "payload_sha256": _sha256(compressed),
            "state_sha256": _sha256(raw),
            "raw_bytes": len(raw),
            "compressed_bytes": len(compressed),
            "loss_prevention": loss_status,
            "eligible_for_rehydration": loss_status != "REVIEW_REQUIRED",
        }
        checkpoint["checkpoint_sha256"] = _checkpoint_digest(checkpoint)
        self._emit("STATE_DEHYDRATED", {
            "session_id": session_id,
            "sequence": sequence,
            "epoch": epoch,
            "raw_bytes": len(raw),
            "compressed_bytes": len(compressed),
            "payload_sha256": checkpoint["payload_sha256"],
            "state_sha256": checkpoint["state_sha256"],
            "checkpoint_sha256": checkpoint["checkpoint_sha256"],
            "loss_prevention": checkpoint["loss_prevention"],
            "eligible_for_rehydration": checkpoint["eligible_for_rehydration"],
            "state_location": "CHECKPOINT_READY_FOR_LOCAL_STORAGE",
        })
        return checkpoint

    def save_checkpoint(self, path: str, checkpoint: Mapping[str, Any]) -> str:
        """Atomically persist a checkpoint locally with owner-only permissions."""
        if not path or str(path).strip() in {"/", "."}:
            raise ValueError("unsafe checkpoint path")
        if checkpoint.get("schema") != "sovereignty.local-checkpoint.v1":
            raise ValueError("unsupported checkpoint schema")
        if checkpoint.get("checkpoint_sha256") != _checkpoint_digest(checkpoint):
            raise ValueError("checkpoint envelope hash mismatch")
        destination = Path(path).expanduser()
        destination.parent.mkdir(parents=True, exist_ok=True)
        serialized = _canonical(dict(checkpoint)) + b"\n"
        temp_name = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb",
                prefix=".sovereignty-checkpoint-",
                dir=str(destination.parent),
                delete=False,
            ) as handle:
                temp_name = handle.name
                os.chmod(temp_name, 0o600)
                handle.write(serialized)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, destination)
            os.chmod(destination, 0o600)
        finally:
            if temp_name and os.path.exists(temp_name):
                os.unlink(temp_name)
        digest = _sha256(serialized)
        self._emit("CHECKPOINT_PERSISTED", {
            "checkpoint_sha256": digest,
            "checkpoint_bytes": len(serialized),
            "storage": "DEVICE_LOCAL",
            "permissions": "0600",
        })
        return digest

    def load_checkpoint(self, path: str) -> dict[str, Any]:
        """Load a persisted checkpoint; cryptographic validation occurs in rehydrate."""
        if not path or str(path).strip() in {"/", "."}:
            raise ValueError("unsafe checkpoint path")
        source = Path(path).expanduser()
        mode = source.stat().st_mode & 0o777
        if mode & 0o077:
            raise PermissionError("checkpoint file permissions must be owner-only (0600)")
        checkpoint = json.loads(source.read_text(encoding="utf-8"))
        if not isinstance(checkpoint, dict) or checkpoint.get("schema") != "sovereignty.local-checkpoint.v1":
            raise ValueError("unsupported checkpoint file")
        return checkpoint

    def approve_checkpoint(self, checkpoint: Mapping[str, Any], *, accepted: bool = False) -> dict[str, Any]:
        """Clear a shrink review after explicit caller acceptance.

        The boolean is not a signed GateOne receipt; an outer authorization
        verifier must enforce the caller's authority before invoking this.
        """
        if not accepted:
            raise PermissionError("explicit loss-review acceptance is required")
        if checkpoint.get("schema") != "sovereignty.local-checkpoint.v1":
            raise ValueError("unsupported checkpoint schema")
        if checkpoint.get("checkpoint_sha256") != _checkpoint_digest(checkpoint):
            raise ValueError("checkpoint envelope hash mismatch")
        if checkpoint.get("loss_prevention") != "REVIEW_REQUIRED":
            raise ValueError("checkpoint is not awaiting loss-prevention review")
        approved = dict(checkpoint)
        approved["loss_prevention"] = "REVIEW_ACCEPTED"
        approved["eligible_for_rehydration"] = True
        approved.pop("checkpoint_sha256", None)
        approved["checkpoint_sha256"] = _checkpoint_digest(approved)
        self._emit("CHECKPOINT_LOSS_REVIEW_ACCEPTED", {
            "session_id": approved["session_id"],
            "sequence": approved["sequence"],
            "epoch": approved["epoch"],
            "checkpoint_sha256": approved["checkpoint_sha256"],
            "authorization": "explicit_caller_acceptance",
        })
        return approved

    def rehydrate(self, checkpoint: Mapping[str, Any], *, expected_session_id: str,
                  minimum_epoch: int = 0) -> dict[str, Any]:
        """Verify and restore a local checkpoint; reject rollback or tampering."""
        if checkpoint.get("schema") != "sovereignty.local-checkpoint.v1":
            raise ValueError("unsupported checkpoint schema")
        if checkpoint.get("checkpoint_sha256") != _checkpoint_digest(checkpoint):
            raise ValueError("checkpoint envelope hash mismatch")
        if not checkpoint.get("eligible_for_rehydration", True):
            raise ValueError("checkpoint is blocked by loss-prevention review")
        if checkpoint.get("session_id") != expected_session_id:
            raise ValueError("checkpoint session mismatch")
        sequence = _nonnegative_int("sequence", checkpoint.get("sequence"))
        epoch = _nonnegative_int("epoch", checkpoint.get("epoch"))
        if epoch < minimum_epoch:
            raise ValueError("checkpoint epoch rollback detected")
        compressed = bytes.fromhex(str(checkpoint.get("payload", "")))
        if _sha256(compressed) != checkpoint.get("payload_sha256"):
            raise ValueError("checkpoint payload hash mismatch")
        raw = gzip.decompress(compressed)
        if _sha256(raw) != checkpoint.get("state_sha256"):
            raise ValueError("checkpoint state hash mismatch")
        state = json.loads(raw.decode("utf-8"))
        self._emit("STATE_REHYDRATED", {
            "session_id": expected_session_id,
            "sequence": sequence,
            "epoch": epoch,
            "raw_bytes": len(raw),
            "compressed_bytes": len(compressed),
            "payload_sha256": checkpoint["payload_sha256"],
            "state_sha256": checkpoint["state_sha256"],
            "state_location": "VERIFIED_CHECKPOINT",
        })
        return state

    def hydrate_mid_session(self, current_state: Mapping[str, Any],
                            incoming_checkpoint: Mapping[str, Any], *,
                            session_id: str, current_sequence: int,
                            current_epoch: int) -> dict[str, Any]:
        """Apply a verified checkpoint only when its lineage advances.

        A mismatch is quarantined: current state is returned unchanged.
        The merge policy is replacement by a complete checkpoint, not a blind
        dictionary merge that could revive stale keys.
        """
        try:
            _nonnegative_int("current_sequence", current_sequence)
            _nonnegative_int("current_epoch", current_epoch)
            next_sequence = _nonnegative_int("sequence", incoming_checkpoint.get("sequence"))
            next_epoch = _nonnegative_int("epoch", incoming_checkpoint.get("epoch"))
            if incoming_checkpoint.get("session_id") != session_id:
                raise ValueError("session mismatch")
            if next_epoch < current_epoch or (next_epoch == current_epoch and next_sequence <= current_sequence):
                raise ValueError("stale checkpoint")
            restored = self.rehydrate(
                incoming_checkpoint,
                expected_session_id=session_id,
                minimum_epoch=current_epoch,
            )
        except Exception as exc:
            self._emit("MID_SESSION_HYDRATION_QUARANTINED", {
                "session_id": session_id,
                "current_sequence": current_sequence,
                "current_epoch": current_epoch,
                "reason_code": type(exc).__name__,
            })
            return {
                "status": "QUARANTINED",
                "state": dict(current_state),
                "sequence": current_sequence,
                "epoch": current_epoch,
            }
        self._emit("MID_SESSION_HYDRATED", {
            "session_id": session_id,
            "previous_sequence": current_sequence,
            "sequence": next_sequence,
            "previous_epoch": current_epoch,
            "epoch": next_epoch,
            "state_sha256": incoming_checkpoint["state_sha256"],
        })
        return {"status": "PASS", "state": restored, "sequence": next_sequence, "epoch": next_epoch}
