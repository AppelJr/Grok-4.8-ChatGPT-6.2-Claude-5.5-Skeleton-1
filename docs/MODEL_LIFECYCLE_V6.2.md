# Sovereignty AI — Dynamic Model Lifecycle and State Efficiency (Release 6.2)

## Purpose

This release makes provider model identifiers dynamic while keeping Sovereignty role names stable. The registry is routing metadata; it does not prove that a provider account has access or that a model executed.

Stable roles include Luna, Terra, Sol, Astra, cyber-primary, cyber-compatibility, Claude reasoning, Claude review, and the optional xAI daily-model role. Active models are selected by provider-listed role-family IDs and creation metadata; a new ID without documented context/output limits remains a release blocker. Provider API identifiers are stored separately and are taken from provider documentation/catalog responses.

## Provider source of truth

| Provider | Discovery source | Lifecycle and metadata |
|---|---|---|
| OpenAI | GET https://api.openai.com/v1/models and official model/deprecation documentation | IDs, created time, optional shutdown date; documented context and output limits/pricing |
| Anthropic | GET https://api.anthropic.com/v1/models | ID, created/deprecated/retirement dates, lifecycle, capabilities, max input and output tokens |
| xAI | GET https://api.x.ai/v1/models and GET /v1/language-models | IDs, creation time, pricing, modalities, aliases/fingerprint and model-specific metadata; disappearance from the authenticated catalog is an availability signal, not a published retirement date |
| GitHub Copilot | Provider documentation and configured product capability | No generic Copilot model-catalog endpoint is assumed by this implementation |
| DuckAI | DuckAI integration capability, not a model-weight catalog | Do not invent model IDs or token limits for a search integration |
| Local Sovereignty runtime | Local capability/health contract | Device-local model IDs and capacities only when measured by the local runtime |

API keys are read from OPENAI_API_KEY, ANTHROPIC_API_KEY, and XAI_API_KEY. They are never included in catalog output or SCAR records.

## Release 6.2 canonical OpenAI roles

The documented API IDs are not all numbered 6.2. Release version 6.2 is the Sovereignty package version; it must not rewrite provider model IDs.

| Sovereignty role | Provider API ID | Context window | Max input | Max output | Input / cached input / output price per MTok |
|---|---|---:|---:|---:|---:|
| Luna | gpt-6-luna | 1.05M | Not separately published | 128K | $0.10 / $0.01 / $0.50 |
| Terra | gpt-6.1-terra | 1.05M | Not separately published | 128K | $1 / $0.05 / $5 |
| Sol | gpt-6.2-sol | 1.05M | 922K | 128K | $2 / $0.10 / $10 |
| Astra | gpt-6.2-astra | 1.05M | 922K | 128K | $8 / $0.40 / $40 |
| Cyber primary | gpt-6-cyber | 1.05M | Not separately published | 128K | $20 / $2 / $100 |
| Cyber compatibility | gpt-5.6-cyber | 400K | Not separately published | 128K | $12.50 / $1.25 / $75 |

GPT-6 Cyber requires Daybreak Red access and approval. Its documentation also states that Privacy Standard Program approval is required for Zero Data Retention. GPT-5.6 Cyber is also available only to Daybreak Red customers. For GPT-6 Cyber requests above 272K input tokens, the documented tier is $40 input / $4 cached input / $150 output per MTok; cache writes are $25 per MTok (30-minute) or $50 (12-hour) at standard context, and double in the long-context tier. The separate legacy API alias gpt-daybreak-red-latest is deprecated and is disabled in the registry. The Daybreak Red program is an access boundary, not a current model ID.

The model parameter count / trained weight count is not published in the cited provider model specifications. It must remain null / NOT_PUBLISHED. Never infer parameter counts from model names, token limits, pricing, or benchmark scores.

Anthropic data-retention constraint: Claude Fable 5.2 and Claude Mythos 5.2 require 30-day data retention and are unavailable under legacy zero-data-retention terms unless Anthropic expressly authorizes the organization. The model registry records this requirement; GateOne policy must confirm the applicable data-handling approval before either model receives private session content.

## Provider deprecation snapshot — December 5, 2026

OpenAI's current deprecation documentation lists these upcoming events:

| Affected model(s) | Shutdown date | Recommended replacement |
|---|---|---|
| GPT-5, GPT-5 mini, GPT-5 nano, GPT-5 Pro, o3 | Dec 11, 2026 | GPT-6.2 Sol, GPT-6.1 Terra, GPT-6 Luna as model-specific mappings |
| GPT-5.5 Cyber Preview | Feb 1, 2027 | Most capable Cyber model available to the account |
| GPT-5.3 Codex | Apr 1, 2027 | GPT-6.2 Sol |
| GPT-5.4 Nano | Apr 1, 2027 | GPT-6 Luna |
| GPT-5.1 | Apr 1, 2027 | GPT-6.2 Sol |
| GPT-Live-1 | Jun 1, 2027 | GPT-Live-1.1 |

Anthropic's deprecation page currently lists Opus 4.5 as deprecated with a Jan 22, 2027 retirement date and Sonnet 4.5 as retired on Anthropic-operated platforms. Its current active model table includes Fable 5.2, Mythos 5.2, Opus 5.5, Sonnet 5.5, and Haiku 5.5 with the tentative retirement dates listed above.

The release script refreshes these provider sources each run. This table is a dated human-readable snapshot, not a substitute for the live catalog.

## Dynamic release process

1. Query each configured provider catalog using its documented API.
2. Read provider model/deprecation documentation and parse explicit replacement relationships.
3. Normalize metadata into a common schema: provider, API model ID, lifecycle, created/deprecated/retirement dates, context limit, max output, modalities, pricing, docs URL, and parameter-count publication status.
4. Match discovered models to stable Sovereignty roles. Use only explicit provider replacement data or a role-family match approved in the registry.
5. Generate release/model-catalog-v6.2.json with source timestamps, provider status, exact IDs, unresolved roles, and a manifest hash.
6. Run role-coverage, compatibility, token-limit, security-access, adapter, and regression gates.
7. A new model may be discovered automatically; production promotion remains a GateOne-authorized release transition. A newer model is not automatically a compatible replacement.
8. Retire an old ID only after replacement validation, cutover evidence, and rollback-window completion.

Run from repository root:

    python3 Models/model_lifecycle.py --release-version 6.2 --output release/model-catalog-v6.2.json

The command exits non-zero if any required role is unresolved. Missing credentials, unavailable APIs, stale catalogs, and unknown lifecycle states are explicit blockers, not passes.

To load a generated manifest into the router, set the local manifest path. The router will not apply it until GateOne acceptance is explicitly supplied:

    SOVEREIGN_MODEL_MANIFEST=release/model-catalog-v6.2.json
    SOVEREIGN_MODEL_MANIFEST_ACCEPTED=1
    SOVEREIGN_ANTHROPIC_30D_RETENTION_ACCEPTED=1

The final variable is required only if Fable 5.2 or Mythos 5.2 should be enabled. Without it, those two models remain disabled and the medical route falls back to Opus 5.5. The accepted manifest is hash-verified and applied to the in-memory registry only. The transition is written to the local evidence sink. A blocked manifest, hash mismatch, version mismatch, unresolved required role, or non-active model fails closed.

Important authorization boundary: SOVEREIGN_MODEL_MANIFEST_ACCEPTED=1 is an explicit local owner-acceptance flag. It is not a signed GateOne authorization receipt, and this code path does not independently verify a GateOne signature or PQC attestation. Bind the flag to the real GateOne verifier before treating this as production authorization.

## Anthropic documented model metadata

| Model | API model ID | Context window | Max output | Input / output price per MTok | Lifecycle note |
|---|---|---:|---:|---:|---|
| Fable 5.2 | claude-fable-5-2 | 1M | 128K | $8 / $40 | Not sooner than Nov 9, 2027 |
| Mythos 5.2 | claude-mythos-5-2 | 1M | 128K | $8 / $40 | Verification required; not sooner than Nov 9, 2027 |
| Opus 5.5 | claude-opus-5-5 | 1M | 128K | $4 / $20 | Not sooner than Sep 22, 2027 |
| Sonnet 5.5 | claude-sonnet-5-5 | 1M | 128K | $2 / $10 | Not sooner than Sep 28, 2027 |
| Haiku 5.5 | claude-haiku-5-5 | 1M | 128K | From $0.10 / $0.50 | Not sooner than Oct 7, 2027 |

The Anthropic Models API supplies lifecycle and max input/output metadata for the authenticated account. Fable 5.2 and Mythos 5.2 carry the separate 30-day retention requirement documented below.

## xAI documented model metadata

| API model ID | Context window | Maximum output | Input / cached input / output price per MTok |
|---|---:|---:|---:|
| grok-4.7 | 500K | Not published on the model page | $2.00 / $0.50 / $6.00 |
| grok-4.20-multi-agent-0309 | 1M | Not published on the model page | $1.25 / $0.20 / $2.50 |

The xAI catalog is account-scoped. A model appearing in the authenticated catalog confirms current API availability to that key; absence is an availability signal, not an official retirement date. The runtime does not invent a retirement date or maximum output limit when xAI has not published one.

The existing SuperGrok-4.8 and Grok-4.8 labels are preserved as Shortcut-level aliases, not asserted as canonical xAI API IDs. The API-backed xAI lane resolves to an authenticated, provider-listed model such as grok-4.7; the multi-agent lane resolves separately to grok-4.20-multi-agent-0309.

## Cyber and security model lanes

- GPT-6 Cyber: primary specialized defensive security lane; Daybreak Red access is required.
- GPT-5.6 Cyber: compatibility/fallback defensive security lane; Daybreak Red access is required.
- Claude Mythos 5.2: high-assurance defensive security lane; requires Anthropic Cyber Verification Program approval. The catalog must confirm the account can access it before routing is enabled. Its documented context is 1M tokens, maximum output 128K tokens, input $8/MTok, output $40/MTok, and retirement no sooner than November 9, 2027.
- GPT-6.2 Astra: high-reasoning escalation.
- GPT-6.2 Sol: general coding and agent work.
- Legacy GPT-5.7-Codex-Cyber remains a disabled internal compatibility alias only; it is not represented as a current provider API model ID.

Cyber model selection does not grant permission to conduct an operation. Authorization, scope, and execution policy remain independent GateOne checks.

## Waste Management, loss prevention, and shrink

The WasteManager records numeric accounting only. It must not receive prompts, completions, private memory, provider keys, or raw user content as SCAR metadata.

Metrics include input/output tokens, cached input, reasoning tokens, generated tokens, retained tokens, discarded tokens, hydrated tokens, and rehydrated tokens.

Shrink density:

    D = discarded_tokens / generated_tokens

If generated_tokens is zero, D is UNREPORTED. It is never coerced to zero. The default review threshold is 0.35 and is configurable. A checkpoint whose measured shrink density exceeds the threshold is marked REVIEW_REQUIRED and cannot be rehydrated until explicitly approved; the state is not silently discarded.

## Dehydration, rehydration, and mid-session hydration

- Dehydration: produce deterministic gzip-compressed canonical JSON with payload, state, and checkpoint-envelope SHA-256 digests.
- Local persistence: call save_checkpoint(); it atomically writes an owner-only (0600) checkpoint. load_checkpoint() rejects files with broader permissions.
- Rehydration: load the checkpoint, then verify envelope hash, session identity, payload hash, state hash, epoch, sequence, and loss-prevention eligibility before restoring.
- Mid-session hydration: hydrate_mid_session() accepts only a complete checkpoint from the same session whose epoch/sequence advances the current state.
- Excessive shrink is quarantined until approve_checkpoint(..., accepted=True) is called after an external authorization decision. This boolean is caller acceptance, not a signed GateOne receipt.
- Stale, cross-session, malformed, or tampered checkpoints are quarantined; current state remains unchanged.
- Checkpoint contents remain local. SCAR receives only event names, counters, identifiers, sequence/epoch, and cryptographic hashes. SHA-256 hashes provide integrity checks, not provider signatures or PQC attestation.
- External providers receive only the transient context authorized for the current execution. Execution permission does not imply state persistence or retention permission.

## Dots / agent-runtime integration

Each dot/agent session uses a scoped session ID and lease. It may:
- emit numeric-only usage counters;
- create a device-local checkpoint;
- rehydrate a verified checkpoint;
- request mid-session hydration;
- release its lease and transient execution state on completion.

A dot does not own canonical state, grant itself authority, or retain another agent's private state after its lease ends.

## Evidence and status semantics

- PASS: the operation was actually run and verified.
- BLOCKED: a required provider/API/credential/access boundary prevented verification.
- UNPROVEN: documentation or registry metadata exists, but runtime behavior was not tested.
- STALE: catalog or evidence exceeded the configured freshness window.
- NOT_PUBLISHED: provider does not publish the requested field, such as model parameter count.

Every release observation should record actor, operation, UTC time, repository/revision, source docs, authorization, network access, files changed, result, and manifest hash. Provider content and credentials are excluded.
