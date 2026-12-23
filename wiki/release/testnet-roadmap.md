---
title: Testnet Roadmap and Reachability
slug: testnet-roadmap
wiki_type: release
status: active
sources:
  - path: whitepaper/07-roadmap.md
    kind: repo
    last_seen: 2026-09-20
crosslinks: [protocol/architecture, protocol/proof-of-publication, implementation/tech-stack]
open_questions:
  - "What measurable hyperlocal forecast target closes the weather-oracle phase?"
answers_filed: []
last_ingest: 2026-12-23
last_lint: 2026-09-20
review_due: 2026-10-20
tags: [release, roadmap, testnet, readiness]
---

# Testnet Roadmap and Reachability

## Current state

The public testnet opened on 2026-10-22. Core L1, libp2p, wallet, commit/reveal,
attestation, and reward-state behavior is implemented. Repository `main`, pinned deployment revisions, and what a
tester can reach are distinct facts.

Anyone can join with a sync-only node: the join guide in `wrfcoin/infra`
(`testnet/JOIN_TESTNET.md`) needs no invite or account. Documentation does not perform deployment,
restart, or repository-visibility actions.

## Capability phases

| Phase | Honest status | Boundary |
|---|---|---|
| Foundation | PARTIAL readiness | Public testnet open; joining is sync-only, and only registered producers make blocks. |
| Weather oracle | PARTIAL | Observation and attestation work; quality, fairness, reachability, and operator gates remain. |
| Meta-OS integration | PLANNED | No cross-chain production workflow is offered. |
| Ecosystem expansion | PLANNED | No WRC-20, RWA, or climate-finance product is offered. |

Completion of a phase is evidence-gated,
not inferred from a historical target date.

## Evidence

- `STATUS.md` is the dated repository-level matrix.
- `whitepaper/07-roadmap.md` separates current and planned capabilities.
- `wrfcoin/infra` owns deployment, launch-gate, and operator evidence.
