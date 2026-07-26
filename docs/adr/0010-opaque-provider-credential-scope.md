# ADR 0010: Opaque per-Job Provider credential scope

- Date: 2026-07-26
- Status: Accepted

## Context

An independent service caller may operate a private OpenAI-compatible relay whose upstream
credential varies per translation Job. LinguaSpindle must let that caller keep Provider cost and
usage isolated without accepting an upstream key, building a vault, or importing the caller's
user, tenant, permission, ownership, or quota model.

A process-global Provider key alone cannot select the relay credential. Omitting the selection
from durable Job state would also make restart recovery unsafe, while omitting it from Job
fingerprints could coalesce or reuse work charged to different credentials.

## Decision

1. Persistent Job creation may accept an optional `credential_scope`. It is a canonical UUID4
   string with no application identity or authorization semantics inside LinguaSpindle.
2. Migration `0005_provider_credential_scope.sql` adds a nullable private Job column. Existing
   Jobs remain unscoped. Scope is excluded from ordinary Job/Profile/Step/Artifact responses,
   snapshots, logs, events, normalized errors, and output.
3. Scope participates in create-Job idempotency, the active Job execution fingerprint, and the
   runtime translation-reuse hash. Different scopes therefore cannot coalesce active work or
   reuse a completed translation. Scoped fingerprints/reuse inputs advance to v2; unscoped v1
   inputs remain byte-for-byte compatible with existing active Jobs and cached translations.
4. For a scoped OpenAI-compatible Job, the runner creates an execution-local Provider view and
   sends `X-LinguaSpindle-Credential-Scope` plus `X-LinguaSpindle-Job-ID` on every Chat
   Completions request. The existing runtime `Authorization: Bearer ...` remains the relay
   authentication credential and is still resolved outside persistent state.
5. A scope is rejected for other Providers. An omitted scope preserves direct standalone
   OpenAI-compatible operation and sends neither routing header.
6. Upstream error bodies are redacted for the runtime key, scope, and Job correlation before
   normalization. Shared Provider instances are never mutated with Job context.
7. The relay and its credential store remain caller-operated external services using the public
   HTTP contract. LinguaSpindle does not depend on their database, identities, or domain objects.

## Relationship to earlier decisions

- ADR 0001 remains authoritative: scope is not a user, tenant, owner, permission, membership,
  quota, or authentication model.
- This ADR extends ADR 0005 and ADR 0008. A non-secret opaque routing reference may be persisted,
  while the actual Provider/relay Bearer and upstream keys remain runtime-only and never
  serialized.
- This ADR extends ADR 0009. Actual credentials remain excluded from fingerprints, but the
  non-secret scope must participate because it changes which external credential pays for work.

## Consequences

- A caller can route recovered Jobs to the same external credential without giving LinguaSpindle
  a secret vault or identity system.
- Distinct billing scopes consume distinct active/reusable work even when source and translation
  policy otherwise match.
- The caller must submit and retain a canonical UUID4 scope and operate a relay that validates
  the shared Bearer, scope, and required Job correlation.
- Database backups contain opaque scopes but no upstream key or reversible key derivative.
- Rollback from schema version 5 restores the complete pre-upgrade data-root backup.
