# Forecasting on the public testnet

**Status — 2026-10-31:** the reference forecast kit is on core4 main at [`tools/forecast-kit`](https://github.com/wrfcoin/core4/tree/main/tools/forecast-kit), and the `wrfcoin` CLI has `forecast commit` and `forecast reveal` with `--validate-only`. This page describes how to use them. It is not a hosted forecasting service and not a promise of credit.

Testnet tokens have no monetary value, and the network may reset. Read the [quickstart](quickstart.md) and [launch facts](facts.md) before preparing a submission.

## In the browser: practice forecast

**Practice only, unpaid.** Open [Make a forecast](https://wrfcoin.com/forecast/new)
and check that the network label says **Testnet**. If forecasts are closed or
unavailable, wait and check again later.

1. Sign in with a wallet that uses **12 or 24 recovery words**. New browser wallets
   default to 24. Keep your existing words unchanged. The forecast form needs only
   your wallet password. Never enter recovery words on that form or send them to support.
2. Passkey wallets cannot sign a forecast yet. If you only have a passkey, you can
   add a separate phrase wallet where offered. Switching signs you out of the
   passkey session and leaves the passkey wallet intact.
3. Choose a station, variable and lead time. Review or edit the suggested value,
   then choose **Sign and submit**. One forecast counts per station, lead time
   and UTC day. Check your forecast history before trying again if you
   [cannot confirm submission](quickstart.md#7-where-to-get-help).

## Read a forecast report

The **Weekly activity** view on `/competitions` counts scored station forecasts.
For six-hour airport temperature results, choose **Forecast accuracy** where
available. Select **Open report** for a public WRFComp `wrfcomp-accuracy-v1`
JSON file, or **View synthetic example** to explore fictional rounds. The
viewer reads the file locally. Keep private entries and receipts out.

Compare mean absolute error (MAE) with the baseline on the same airport and
target pairs. Positive bias means forecasts were too warm on average. Held
rounds and missed invitations have no scores. **People** includes manual edits
under opt-in aliases. **Models** shows unedited results by release. Each award
column is a separate simulation. No WRF is paid.

The viewer displays the supplied results and evidence hashes. Independent
verification requires the original evidence and a separate witness. The kit
below is a separate workflow for running your own model.

## Installation

You need Python 3.10 or newer (standard library only), a Rust toolchain to build the `wrfcoin` CLI, and git. The optional learned model also needs NumPy and ONNX Runtime.

```sh
git clone https://github.com/wrfcoin/core4.git && cd core4
cargo build --release -p wrfcoin_cli          # the CLI binary is target/release/wrfcoin
python3 tools/forecast-kit/forecast_kit.py --help
python3 -m unittest discover -s tools/forecast-kit/tests -v   # offline self-check, no model needed
```

The kit's [README](https://github.com/wrfcoin/core4/blob/main/tools/forecast-kit/README.md) is the full reference for every command and flag. Use chain ID `888` and network `testnet` wherever it asks for them; its examples may show an older chain ID. The steps below summarise it.

## What is available and what is pending

The kit fetches observations, predicts, and writes files plus **validate-only** CLI commands; it does not submit transactions. The wallet owner decides whether to submit each commit and reveal. Source preparation, transaction acceptance, finalization and credited rewards are separate outcomes.

**Forecast pay is not accuracy-based on chain yet.** A paid forecast's reward is the block's contribution budget scaled by a *skill* value, the oracles' confidence in the forecast, and reward multipliers. Today the skill value comes from one of two places:

- an **oracle score receipt** attached to the reveal. The chain accepts its skill score only if the receipt is well formed, its signature is valid, the signer is an authorized oracle, its manifest digest matches the reveal's manifest, and its commit ID matches the reveal. It does not check how the score was worked out;
- with no score receipt, a **fixed formula on the forecast manifest**: a base of 0.5 when an attached *compute receipt* (a separate thing from a score receipt) has a work hash equal to the manifest's output hash, or 0.3 with no compute receipt, plus 0.02 per declared output variable (up to 0.3) and 0.01 per 6 hours of declared horizon beyond 6 hours (up to 0.1). If an attached compute receipt's work hash does not match, the formula's check fails and a baseline skill of 0.1 is used instead.

An attached score receipt that fails any of the checks above does not fall back to the formula: the node refuses the reveal at submission. A receipt missing a required field (such as `nonce`) cannot be parsed and gets HTTP 400 `BAD_REQUEST`. A receipt that parses but fails the checks gets HTTP 422: `UNPROCESSABLE_ENTITY` when the receipt's own validation fails, and `INVALID_FORECAST_RECEIPT` when its nonce is blank, it does not bind this commit and manifest, its signature is invalid, or the oracle registry refuses it. Leave the receipt off rather than attach one you are unsure of.

There is no on-chain accuracy comparison. A score receipt's signer may score forecasts against observations off chain (the reference [scorer job](https://github.com/wrfcoin/core4/blob/main/tools/forecast-kit/scorer_job.py) does), but consensus accepts the signed skill without recomputing it, and the formula path reads only the manifest's declared fields and the compute receipt's hash, never the forecast values. Score receipts also need the receipt signer deployed with an authorized oracle key and a scoring policy; signer source alone does not establish that service. Accuracy-scored forecast pay, computed on chain from later observations, is planned for a later node release. None of this is a guarantee of payment.

Stations lacking humidity cannot supply truth for a three-variable learned forecast: predictions can fall back to the variables present, but scoring only those reported variables is **pending** integration and validation, not a shipped payout promise.

## 1. Fetch observations

The `fetch-observations` step supports the public backend's short chain tail, a node's longer history using a Reader credential, or a local CSV. An hourly read can grow a deduplicated local store without submitting anything.

Public aliases and on-chain station IDs are different: identify the correct on-chain ID from the selected observation's commit status and use that ID consistently in the forecast and manifest. Never submit a forecast still labelled with an alias or placeholder. Do not put credentials, private locations or full configuration files in shared reports.

## 2. Predict

The `predict` step writes `forecast.json` and `window.json` for a six-hour-ahead forecast. The learned model needs a complete 24-hour input window; incomplete inputs or missing model data trigger a labelled persistence fallback. Missing observations are a data limitation, not evidence of model skill.

## 3. Prepare and validate a commit

The `prepare-commit` step writes `data.json`, `manifest.json`, `commit.json` and a `commit.sh` script that calls `wrfcoin forecast commit --validate-only`. Validation parses and signs the request locally and returns `submitted: false`; it is not transaction submission.

Use the correct station, forecast window, wallet address and chain binding. The wallet must be bound to the node's Contributor credential, and its owner-controlled signing key file must have mode 0600. Compare the CLI's returned commit ID with `commit.json` and stop if they differ.

## 4. The owner submits and later reveals

After reviewing the generated files, destination node and chain binding, the wallet owner can submit through `wrfcoin forecast commit` using the published CLI's documented authentication, without `--validate-only`. This is a chain write; retain the response and transaction ID rather than treating successful local validation as submission.

Wait until the forecast's target time before the `prepare-reveal` step. It checks the prepared files and produces a validate-only `wrfcoin forecast reveal` command; attach an oracle receipt only if one has been issued for this commit and manifest. Structural binding checks are not proof of oracle authorization or final consensus acceptance. Do not bypass the target-time check for a real submission.

After reviewing the validation result, the owner may submit the reveal through the matching CLI without `--validate-only`. The preparation kit itself must remain read-only with respect to the chain.

## 5. Read the receipt, status and credit

Keep the manifest digest, commit ID, transaction IDs and any signed receipt together. The kit's `status` command reads commit status; inspect the receipt's skill and oracle identity, check that status, and separately inspect wallet history for credit. Neither a model score nor a submission response proves credit. If status or history is unavailable, record it as unknown rather than inventing a reward.

## Skill and truth

Skill measures forecast error relative to a reference, usually on a 0–1 scale, but the prototype's per-forecast climatology comparison and the library's RMSE-based metric are different definitions. Consensus consumes an authorized signed receipt; it does not independently observe the weather. A station's attested later observation is not the same evidence as an independent reference analysis.

The scorer's truth-source note is published in core4 at [`docs/forecast/scorer-truth-source.md`](https://github.com/wrfcoin/core4/blob/main/docs/forecast/scorer-truth-source.md), with the missing-variable rule in [`variable-subset-scoring.md`](https://github.com/wrfcoin/core4/blob/main/docs/forecast/variable-subset-scoring.md). Read them before treating a skill value as comparable across methods. For broader implemented-versus-planned boundaries, see [implementation status](../STATUS.md).

## A bounded weekly routine for an agent

- Hourly: fetch observations for a small station watch list, without submitting.
- At most N times per station per day: predict and prepare/validate files for the owner's review queue.
- After each target time: prepare/validate the reveal, adding a receipt only if the oracle issued one.
- Daily: check pending commit status and reconcile credited wallet history.
- Weekly: compare held-out predictions with a persistence reference and record the metric definition, coverage and missing data before changing models.

The planned workload is `N × station count × 7` commits per week, not a quota grant; respect current node limits and keep compute and submission budgets separate. Anti-gaming scoring exists in the kit's oracle scorer (`scorer_job.py`, off unless `FORECAST_ANTI_GAMING=1`); that is source, not a deployed oracle. Per-forecaster quotas remain separate work. No cron job should silently turn validation into spending or chain submission.

Return to [software availability](downloads.md) or ask a non-sensitive question through [testnet support](https://github.com/wrfcoin/testnet-support).
