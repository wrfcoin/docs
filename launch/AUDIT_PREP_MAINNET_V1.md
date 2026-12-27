# WRFCoin Mainnet v1: scope for an external security review

What an external reviewer needs to start: which repositories are in scope, which parts carry the most risk, and in which order to read them. It is not a launch decision, an audit result or a list of findings.

- **Found a weakness?** Write to `security@wrfcoin.com` (see [`SECURITY.md`](../SECURITY.md)). Please do not open a public issue.
- **Status of the software:** [`STATUS.md`](../STATUS.md).
- Reviewers under an agreement get our own list of findings and open points directly from us. It is not published.

## 1. Scope

| Repository | Role | Main areas to review |
| --- | --- | --- |
| `wrfcoin/core4` | The chain: node, shared protocol, networking, HTTP API, forecast scoring tools | Same result on every node, block and state rules, producer and attester sets, finality, networking, signing |
| `wrfcoin/backend` | API for the website and the phone app | Sign-in, checks on signed transfers, limits, file reads |
| `wrfcoin/frontend` | Website and web wallet | Key derivation and storage in the browser, passkeys, input checks |
| `wrfcoin/mobile` | Phone app and phone station | Keys on the device, signing, release builds |
| `wrfcoin/infra` | Deployment files and guides | Separation of tokens and keys, container setup, proxy settings |
| `wrfcoin/desktop` | Desktop app | Local keys, installer checks |
| `wrfcoin/storage-providers` | Public weather archive tools | Integrity of the files, privacy checks, safe writes |
| `wrfcoin/wrfcomp` | Forecast comparison tools | The border to the node and the scoring tools |

Not part of Mainnet v1: `wrfcoin/smart-contracts` (reference and planned work), `wrfcoin/defi-protocols` (simulated quotes only, no custody) and archived repositories.

## 2. Where trust changes hands

| Area | Start here | What must hold |
| --- | --- | --- |
| Networking | `core4/p2p/src/` | A peer nobody knows cannot use up memory, processing time or connections |
| HTTP API | `core4/native-chain/src/bin/launch_api/` | Each token opens only its own routes; limits apply to every caller |
| Block and state rules | `core4/shared-protocol/src/blockchain/`, `core4/shared-protocol/src/consensus/` | Every node reaches the same state root from the same blocks, today and in a replay from block 1 |
| Producer and attester sets | `core4/shared-protocol/src/consensus/`, `core4/shared-protocol/src/oracle/` | One key counts once; a change needs an authorized signature |
| Wallets and signing | `frontend/src/services/walletCrypto/`, `mobile/lib/services/crypto/`, `backend/server/routes/` | Keys never leave the device; a signature is valid for one purpose, one chain and one use |
| Weather checks and forecast scoring | `core4/shared-protocol/src/weather/`, `core4/tools/forecast-kit/` | Bad or missing reference data never costs an honest station; scores can be computed again |
| Weather archive | `storage-providers/scripts/` | A published file matches its digest; no private data gets in |

## 3. Decisions that stay with the project owner

- **Producer seats:** no outside producer can be seated until producer bonds exist.
- **Consensus feature schedules:** on Mainnet, every feature in `core4/shared-protocol/src/crypto/mainnet.rs` (`FEATURES`) must be active from height 2. The one choice at genesis is whether `paymaster` and `transfer_fee_burn` are both added or both left out. Later features are scheduled by the owner. An active feature does not mean that anybody is paid.
- **Archive licence:** not decided yet, so nothing is published under one.

## 4. Suggested reading order

1. Block and state rules, producer and attester sets, finality.
2. Signing from the wallet to the chain, across `core4`, `backend`, `frontend` and `mobile`.
3. Networking and the HTTP API.
4. Deployment files: tokens, keys and proxy settings.
5. Weather checks, forecast scoring and the archive.
