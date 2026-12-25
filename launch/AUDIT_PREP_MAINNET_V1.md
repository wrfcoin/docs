# WRFCoin Mainnet v1 — External Audit Preparation Bundle

Prepared: **2026-12-25**. Concise threat model, attack-surface map, pre-audit hardening inventory, residual risk register, and recommended review order for external security auditors evaluating WRFCoin Mainnet v1 readiness.

- **Security contact:** `security@wrfcoin.com` (see [`SECURITY.md`](../SECURITY.md); do not open public issues with exploit details).
- **Status baseline:** [`STATUS.md`](../STATUS.md) describes source status; this document tracks pre-audit hardening draft PRs opened on top of `main`. It is **not** a launch GO or deployment certification.
- **No secrets / no internal topology:** Public repo references only; no private keys, API tokens, HSM PINs, or internal hostnames/IPs are included here.

---

## 1. Scope

### In-Scope Mainnet v1 Repositories
| Repository | Role in Mainnet v1 | Primary Security Surface |
| --- | --- | --- |
| `wrfcoin/core4` | L1 node (`native-chain` / `launch_api`), `shared-protocol`, `p2p`, `consensus-engines`, `execution-engine`, `tools/forecast-kit`, `tools/cli/WrfcoinCLI` | Consensus determinism, Proof-of-Publication, BFT finality, state transitions, oracle/producer quorums, P2P gossip/sync/quotas, HTTP API, slashing, offline signing |
| `wrfcoin/backend` | Authenticated API relay, wallet transfer contract, passkey send relay, weather/world-forecast endpoints | JWT ownership binding, client-signed transfer validation, chain/network pinning, symlink-safe file reads, rate limiting, secret-free logging |
| `wrfcoin/frontend` | First-party web wallet (phrase + passkey), explorer, public world-forecast UI, downloads page | Client-side BIP-39/SLIP-0010 ed25519 & hybrid PQ key derivation, AES-GCM vault, WebAuthn P-256 passkey flows, input validation, feature flags |
| `wrfcoin/mobile` | First-party mobile wallet & phone weather station client | On-device ed25519 key derivation/storage, client-signed transfer framing, station signing, release artifact signing |
| `wrfcoin/infra` | Compose overlays, edge configs, onboarding templates, operational runbooks | Container/volume isolation, role-separated tokens, HSM/SoftHSM provisioning flags, reverse-proxy/trusted-proxy posture |
| `wrfcoin/desktop` | Desktop wallet / node operator shell | Local custody boundary, installer integrity & signing |
| `wrfcoin/wrfcomp` | Companion compute/forecast tooling | Integration boundaries with node & `forecast-kit` |
| `wrfcoin/storage-providers` | Archive format 2 packing, verification, mirror, daily publish, removal tools | Symlink safety, CID/digest verification, atomic writes, disk-reserve protection, privacy scanning, licence gate |

### Out-of-Scope Repositories
- **`wrfcoin/smart-contracts`** — Reference protocol / planned L2, WRC-20, marketplace, and bridge contracts; **not** part of Mainnet v1 L1 launch.
- **`wrfcoin/defi-protocols`** — Standalone simulated quote-only service (`simulated:true`); no custody, settlement, or chain writes.
- **Archived standalone `meteo-types` / `forecast-score`** — Historical reference repositories (canonical scoring lives in `core4`).

---

## 2. Attack-Surface Map

| Surface | Components | Trust Boundary & Key Invariants |
| --- | --- | --- |
| **P2P gossip, sync, handshakes & quotas** | `core4/p2p/src/{node,scoring,handshake_guard,handshake_redelivery,bootstrap_redial,gossip_watchdog,slots,preauth_budget,sync_limits}.rs` | Unauthenticated/unproven peers cannot exhaust memory, CPU (ed25519 verify ops), or shared pre-auth bytes (`64 MiB/s`); IPv4-mapped IPv6 canonicalized to IPv4 so dual-stack peers cannot collide or bypass `/24` diversity; active rate/verify windows retained across disconnect flapping and capped at `8,192` with amortized `next_possible_expiry` pruning; reserved outbound slots cannot be displaced by inbound floods. |
| **HTTP `launch_api`, `OriginGuard` & rate limiter** | `core4/native-chain/src/bin/launch_api/{rate_limit,helpers}.rs`, `routes/{origin,transactions,oracle,producer_set,stake,rewards,network,chain}.rs` | Role-separated bearer tokens (`Reader`, `Oracle`, `Operator`); `OriginGuard` fails closed on duplicate or non-UTF-8 `Host`/`Origin`/`Sec-Fetch-Site` and rejects userinfo/query/fragment/backslash authority tricks; HTTP rate limiter masks native IPv6 to `/64`, maps IPv4-mapped IPv6 to IPv4, fails closed at `MAX_TRACKED_IPS` with amortized pruning; replay keys & rate-limit buckets normalize canonical hex/trimmed inputs. |
| **Wallet key derivation, client signing & passkeys** | `frontend/src/services/walletCrypto/*`, `frontend/src/services/walletVault.ts`, `frontend/src/components/wallet/VaultSend.tsx`, `frontend/src/pages/PasskeyWalletPage.tsx`, `mobile/lib/services/crypto/*`, `backend/server/routes/{wallet-transfer-contract,wallet-routes,wallet-passkey-send-routes}.js` | BIP-39 (lowercased + whitespace-normalized) → SLIP-0010 ed25519 master key (no child path) → `0x` + `SHA3-256(pk)[..20]` (lowercase); zero private-key handling on `backend`; `wrfcoin_transparent_transfer_auth_v2` byte-identical across clients; strict type/bounds validation on `amount` (`1..=2^53-1`), `nonce` (`0..=2^64-1`), hex lengths; mutually exclusive auth modes (`auth_pubkey`/`auth_signature` + optional `security_key_auth` vs. `session_key_auth` vs. `tagged_key_auth` vs. `passkey_auth`); JWT `sub` ownership binding on authenticated routes; WebAuthn P-256 low-`s` canonicalization and public-only `localStorage`. |
| **Consensus, producer/oracle quorum & slashing** | `core4/shared-protocol/src/{common/constants,blockchain/state,consensus/producer_set,consensus/producer_set_tx,consensus/proof_of_publishing,weather/reference,weather/station_reference,security/slashing}.rs`, `native-chain/src/bin/launch_api/{bft_runtime,finality_events}.rs` | `MAX_ORACLE_SET_SIZE = 256`, `1 <= oracle_quorum <= oracle_set.len()`, unique decoded ed25519 keys (legacy uppercase replay preserves historical state root); atomic `ApplyOracleRegistration`; `producer_id` trimmed/non-empty and validated across mempool, classifier, and state; `PRODUCER_SET_CHANGE_MIN_LEAD_BLOCKS = 512`; overflow-safe timestamp diff & non-finite reference handling; saturating slashing streak & circuit-breaker counters; INV-FINALITY-1 conflict halts to read-only. |
| **Oracle attestation & `forecast-kit`** | `core4/tools/forecast-kit/{forecast_kit,scorer_job}.py`, `core4/tools/cli/WrfcoinCLI/src/forecast_receipt.rs` | Explicit opt-in gates (`FORECAST_SIGNER_ENABLED=1`, mandatory `SKILL_DEFINITION`, `forecaster_key_binding` active); strict finite non-bool numeric checks; duplicate `commit_id` refusal; full pre-sign validation including boolean `decision.selected`, unique submitted IDs, and `allow_nan=False` pre-serialization of every `score` and `metrics` payload before writing files or invoking the signer; GET-only HTTP helpers with bearer redaction. |
| **Archive format 2 & mirror** | `storage-providers/scripts/archive_{verify,keeper,mirror,daily,index,remove,publish}.py` | `O_NOFOLLOW` on leaf/object/lock opens and `lexists` symlink checks on `lock`/`index.json`/`objects/`; canonical lowercase unpadded base32 CID validation; format-2 chunk declared length/network/day/station verification; disk-floor check before rewriting changed `index.json` (and zero write on unchanged refresh); strict `station-days-YYYY-MM-DD.json` naming; atomic temp+fsync+replace writes; privacy scan & `LICENCE_OPEN` publish gate. |
| **NOAA GFS world-forecast job & API** | `backend/shared/forecast/{world-forecast-file,world-forecast-job,grib-point}.ts`, `backend/scripts/world-forecast-job.mjs`, `backend/server/routes/world-forecast-routes.ts`, `frontend/src/components/Forecast/worldForecastModel.ts` | Default-OFF feature flags; `O_NOFOLLOW` on pointer/data opens; strict `SQUARE_RE` + coordinate bounds (`±90`, `±180`); shell-free GRIB extraction; SHA-256 read-back + atomic rename; future clock-skew tolerance clamped to `ageHours: 0` (matching frontend non-negative check and `--check` cutoff); negative/non-finite/out-of-range bearing `[0, 360]` validation. |

---

## 3. Pre-Audit Hardening Draft PRs (12 PRs Across 5 Repositories)

All PRs below are opened as **draft** against `main`.

| # | Repo / PR | Branch | Head Commit | Hardening Summary / Bugs Closed |
| --- | --- | --- | --- | --- |
| 1 | `core4` [#468](https://github.com/wrfcoin/core4/pull/468) | `launch/m1-1-quorum-hardening` | `38b57a7` | Enforced `MAX_ORACLE_SET_SIZE` (256) in state; rejected empty/duplicate decoded oracle keys (case-folded bypass); made `ApplyOracleRegistration` fail before mutating state; tightened `producer_id` hygiene & `verify_stateless` parity; preserved legacy uppercase replay state roots & explicit signing-key lookups; sorted entries for determinism lint. |
| 2 | `core4` [#469](https://github.com/wrfcoin/core4/pull/469) | `launch/m1-2-p2p-finality` | `a8bad39` | Canonicalized IPv4-mapped IPv6 in `scoring.rs`, `handshake_guard.rs`, and `slots.rs` (`/24` diversity); prevented unnecessary eviction at capacity in `PersistentScore::note_address`; deduplicated watchdog probe targets; avoided `Vec::with_capacity` input-panic lint; guarded `bft_finality_votes_received_total` against duplicate-vote inflation with serialized `+1` / `0` test assertions. |
| 3 | `core4` [#470](https://github.com/wrfcoin/core4/pull/470) | `launch/m1-2b-joiner-flood-hardening` | `afb88ef` | IPv6 `/64` HTTP rate-limit normalization & post-prune fail-closed cap; retained P2P inbound rate & verify-budget windows across disconnects with `8,192` caps; checked per-peer inbound ceilings before shared `preauth_budget`; amortized full prune sweeps across all three tables using `last_prune_at` / `next_possible_expiry`. |
| 4 | `core4` [#471](https://github.com/wrfcoin/core4/pull/471) | `launch/m2-1-forecast-kit-scoring` | `9acea10` | Strict finite/non-bool numeric checks, `allow_nan=False`, anti-gaming/reference validation, duplicate `commit_id` refusal, variable-subset omission labels, strict boolean `decision.selected` & unique response IDs, and pre-sign `json.dumps(..., allow_nan=False)` serialization of full `score` and `metrics` before any write or signer call. |
| 5 | `core4` [#472](https://github.com/wrfcoin/core4/pull/472) | `launch/m2-2-station-fairness-slashing` | `ce0154a` | Overflow-free `abs_diff` timestamp pairing; skipped non-finite *reference* readings (while keeping non-finite *observed* readings as `Outlier`); `saturating_add(1)` on `SlashingEngine` streak and `SlashingCircuitBreaker` counters. |
| 6 | `core4` [#473](https://github.com/wrfcoin/core4/pull/473) | `launch/m3-1-commit-reveal-stake-hardening` | `57c7d76` | Canonicalized trimmed signer pubkey & nonce in permissionless replay keys/fingerprints; normalized legacy replay keys and contribution-commit rate-limit buckets; hardened `OriginGuard` against duplicate/non-UTF-8 headers and `@`/`?`/`#`/`\` authority bypasses. |
| 7 | `infra` [#321](https://github.com/wrfcoin/infra/pull/321) | `launch/m1-3-external-operator-onboarding` | `42bedb6` | Added generic external operator onboarding guide & non-secret `.env.external-attester.example`; Step 4 preflight passes `--env-file` explicitly, emits only mount `source`/`target` pairs, env key names, and `WRFCOIN_ATTESTER_HSM_PROVISION`, and fails closed unless mounted volumes equal exactly `oracle-attester-data` → `/app/data`. |
| 8 | `storage-providers` [#106](https://github.com/wrfcoin/storage-providers/pull/106) | `launch/m2-4-archive-integrity` | `6d4942f` | `O_NOFOLLOW`/`lexists` symlink defenses across verify, keeper, mirror, daily, index, and remove; strict lowercase unpadded CID & filename checks; format-2 chunk validation in mirror; disk-floor check before rewriting changed `index.json`; skipped index write on unchanged refresh at reserve floor. |
| 9 | `backend` [#241](https://github.com/wrfcoin/backend/pull/241) | `launch/m2-3-world-forecast-readiness` | `d972be2` | `O_NOFOLLOW` on forecast pointer/data files; coordinate/non-finite/future-skew guards; clamped tolerated future skew `ageHours` to `0` with matching `--check` health-check cutoff tests. |
| 10 | `backend` [#242](https://github.com/wrfcoin/backend/pull/242) | `launch/m3-2-auth-signing-audit` | `7867728` | Eliminated array/object/non-safe-integer coercion in `parseBaseUnits` and shared `parseNonce` (reused by passkey send relay); required `typeof === 'string'` before hex regex checks on `auth_pubkey` / `auth_signature`. |
| 11 | `frontend` [#237](https://github.com/wrfcoin/frontend/pull/237) | `launch/m2-3-world-forecast-readiness` | `17af7ff` | Finite/non-negative display & ingest guards across `worldForecastModel.ts`; rejected/omitted `windFromDegrees` outside `[0, 360]` (preventing `COMPASS[-2]` rendering); aligned `ageHours: 0` contract with backend skew clamping. |
| 12 | `frontend` [#238](https://github.com/wrfcoin/frontend/pull/238) | `launch/m3-2-auth-signing-audit` | `4ab98a0` | Lowercased mnemonics before NFKD/PBKDF2 in `firstPartyKeys.ts` and `pqHybrid.ts` to match `mobile` `WalletSetupService.importFromMnemonic` while keeping BIP-39 passphrase case-sensitive. |

---

## 4. Known Open Risks & Residual Items for External Auditors

### Technical / Code Follow-Ups
1. **Supply-chain / dependency vulnerabilities (`core4` issue `#434`):** GitHub Dependabot reports 54 alerts on `core4` default branch (1 critical, 13 high, 31 moderate, 9 low), 12 on `backend` (3 high, 9 moderate), 5 on `frontend` (2 high, 3 moderate), and 1 on `infra` (1 moderate). External review should triage reachability and require lockfile upgrades before Mainnet v1.
2. **`core4` `p2p_events.rs:3102` duplicate-vote metric:** Still calls `CORE_METRICS.bft_finality_votes_received_total.inc()` unconditionally after `submit_vote_verified` (out of scope for PR #469; telemetry accuracy only, not consensus).
3. **`core4` PR #473 review note:** Signer throttling test should use distinct nonces so replay rejection cannot mask a rate-limit bucket regression.
4. **`core4` `WeatherDataAdmission` / `PerOwnerBoundedMap`:** Capped per owner (`DEFAULT_MAX_ENTRIES_PER_PEER = 4,096`) and swept every 512 admissions (`WEATHER_DATA_NONCE_TTL`), but has no global owner-count cap by design (avoids evicting honest replay state). Assess memory bound under sustained ephemeral `PeerId` churn inside the 10-minute TTL.
5. **`core4` `sync_limits.rs` empty-response retries:** Follow-up item noted during M1.2b for sustained empty-response churn (`core4-archive#3167`).
6. **`core4` oracle registration batch ceiling:** `POST /transactions/oracle/registrations` carries O(N²) absolute-set payloads under the 64 KiB JSON body cap (~20 oracles per ceremony batch ceiling vs. `MAX_ORACLE_SET_SIZE = 256`).
7. **`core4` `MAX_PRODUCER_SET_MEMBERS` (`16`) vs. `MAX_GENESIS_PRODUCERS` (`64`):** Intentional/historical divergence; verify transition invariants when expanding committees.
8. **`core4` `p2p/src/node.rs::redial_disconnected_bootstrap_peers`:** Logs `warn!` and increments `diversity_rejection` on every tick when `enforce = true` skips a bootstrap peer without advancing `next_attempt`.
9. **`core4` outbound IPv6 diversity:** `slots.rs` excludes native IPv6 from outbound `/24` diversity (IPv6 `/64` coverage is enforced on inbound `crate::quota`).
10. **`mobile` wallet hardening (Flutter CI required):**
    - `lib/services/crypto/signed_transfer.dart`: add lowercase `^0x[0-9a-f]{40}$` validation on `from`/`to` and assert `chainAddressFromEd25519(signer.publicKey) == from.toLowerCase()` before signing.
    - `lib/services/crypto/wallet_setup_service.dart`: align Unicode NFKD normalization with `frontend`; confirm optional BIP-39 passphrase posture remains documented as empty-only.
11. **`backend` low-priority defense-in-depth notes:**
    - `parseSignedTransfer` delegates `ed25519PublicKeyToLaunchAddress(authPubkey) === from.toLowerCase()` verification to `core4` (existing unit tests use dummy pubkeys; login and governance vote routes already check it locally).
    - `wallet-routes.js:69` contains unused dead helper `wrfToBaseUnits`.
    - `wallet-routes.js:790` passes raw `error` object to `logger.error` (tighten to `error?.message` for consistency with `wallet-passkey-send-routes.js`).
    - `from`/`to` are intentionally forwarded verbatim to `core4` because the signed preimage frames raw bytes.
12. **Unbuilt / environment-gated tests noted during pre-audit:** `forecast-score-batch` binary E2E tests (4 skipped in `core4/tools/forecast-kit/tests`), real-GRIB ecCodes test (1 skipped in `backend`), `infra/testnet/tests/test_oracle_auth.sh` (pre-existing missing sibling `test_oracle.sh`), and `docker compose` CLI render checks must run in CI / staging host environments.

### Human-Gate / Owner Activation Decisions (Not Pre-Enabled)
- **Producer bonds (`producer_set_tx::producer_bond_units`):** Currently returns `None`, refusing all outsider block-producer seats until bonds (`10 × NODE_BOND_UNITS`) ship and governance approves any `producer_set_change_v1` envelope.
- **Consensus feature schedules:** For 111/mainnet, Core4 requires `0:v2` and **every** entry in `core4/shared-protocol/src/crypto/mainnet.rs` (`FEATURES`) at height 2, including `bft_finality_v1`, `station_owner_slash_identity`, `forecaster_key_binding` and `node_share_settlement`. The only genesis choice in `validate_schedule` is whether to add both `paymaster` and `transfer_fee_burn` at height 2 or omit both. Adding `reference_sea_level_pressure` to that genesis list fails validation. Review any later schedule extension separately. Check the proposed release input against the pinned Core4 revision before cutover. Activation alone does not establish a service payout.
- **P2P enforcement switches:** `HandshakeLimits.enforce` and `OutboundDiversityPolicy.enforce` default to `false` (observe-only); flipping requires live multi-operator telemetry review.
- **Forecast & world-forecast gates:** `FORECAST_SIGNER_ENABLED`, `FORECAST_ANTI_GAMING`, `WORLD_FORECAST_JOB_ENABLED`, `WORLD_FORECAST_ENABLED`, and `VITE_ENABLE_WORLD_FORECAST` remain OFF by default.
- **Archive dataset licence:** `storage-providers/scripts/archive_readme.txt` still contains `NOT DECIDED YET`, blocking live public publishing (`publish: true`).
- **Release artifact signing:** Confirm detached signatures and signer identity for all published desktop/mobile/node installers (see [`STATUS.md`](../STATUS.md)).
- **Merge order for pre-audit PRs:** Merge `core4` PRs #468–#470 before directing external operators to enforce `infra` #321 onboarding instructions.

---

## 5. Recommended External Audit Focus Order

### P0 — Consensus, State Integrity & Cryptographic Signing
1. `core4/shared-protocol/src/blockchain/state.rs`, `consensus/{producer_set,producer_set_tx,proof_of_publishing}.rs`, `security/slashing.rs` — determinism, legacy replay compatibility, quorum/bond invariants, state-root integrity, and overflow/panic safety.
2. `core4/native-chain/src/bin/launch_api/{bft_runtime,finality_events}.rs` — committee epoch switching, equivocation handling, certificate verification, and INV-FINALITY-1 halt semantics.
3. End-to-end client-signed transfer & passkey verification across `core4` `authorize_debit` / `passkey.rs`, `backend/server/routes/{wallet-transfer-contract,wallet-routes,wallet-passkey-send-routes}.js`, `frontend/src/services/walletCrypto/*`, and `mobile/lib/services/crypto/*` — preimage parity, domain separation, replay/nonce monotonicity, WebAuthn low-`s`, and hybrid PQ transitions.
4. `core4` issue `#434` and dependency vulnerability triage across in-scope repos.

### P1 — P2P / HTTP DoS, Auth & Operator Boundary
1. `core4/p2p/src/{node,preauth_budget,scoring,handshake_guard,slots,sync_limits,gossip_watchdog}.rs` — memory/CPU bounds under ephemeral `PeerId` churn, `WeatherDataAdmission` memory ceiling, dual-stack IPv4/IPv6 canonicalization, and `enforce = true` behavior.
2. `core4/native-chain/src/bin/launch_api/{rate_limit,helpers}.rs`, `routes/{origin,transactions,oracle,rewards,stake}.rs` — `OriginGuard` bypass resistance, token role separation, replay-key canonicalization, and file-key custody (`rewards.rs`).
3. `infra/testnet/` compose overlays, role-token isolation, HSM/SoftHSM provisioning flags, and `EXTERNAL_OPERATOR_ONBOARDING.md`.

### P2 — Weather, Forecast & Archive Pipelines
1. `core4/tools/forecast-kit/{forecast_kit,scorer_job}.py` and `WrfcoinCLI/src/forecast_receipt.rs` — scoring determinism, non-finite handling, anti-gaming copy detection, duplicate `commit_id` refusal, and offline signer custody.
2. `core4/shared-protocol/src/weather/{reference,station_reference}.rs` — outlier fairness, DEM/pressure handling, and pairing cutoffs.
3. `storage-providers/scripts/archive_*.py` — symlink containment, format-2 chunk validation, privacy scanning, disk-floor protection, and atomic publish order.
4. `backend/shared/forecast/*`, `backend/server/routes/world-forecast-routes.ts`, and `frontend/src/components/Forecast/worldForecastModel.ts` — symlink safety, coordinate/bearing bounds, and skew-clamping contract.
