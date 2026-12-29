# WRFCoin public testnet quickstart

> **Chain 888:** balances restarted from the new genesis; previous-chain balances and activation heights do not carry over. The genesis hash, published at launch on 2026-10-22, is `553a3758386d9631037d7469686acb4a121ced81dcf5cde256e2d05667c5f332`.

For the forecaster workflow and its current limits, read [Forecasting on the testnet](forecasting.md).

WRFCoin is a public blockchain for weather data. Personal weather stations and phones contribute observations, forecasts are published against them, and the chain rewards the contributions it can verify. The public testnet opened on **2026-10-22**.

> **This is a test network.** Testnet WRF has no monetary value. The network may reset without notice. No migration to a mainnet is promised or implied. Nobody on the team will ever ask for your recovery words or your station's API keys.

This guide covers the website at **<https://wrfcoin.com>** and the Android app. Get the Android app from [wrfcoin.com/downloads](https://wrfcoin.com/downloads).

For software availability, platform status and checksum instructions, see
[Get the software](downloads.md).

[Read the facts page](facts.md) for release, platform, network and validation boundaries.

## 1. Get a wallet

**To connect a station or submit a forecast, choose a wallet with recovery words.** Passkey wallets cannot earn station rewards or sign forecasts yet. [Browser practice forecasts](forecasting.md) are unpaid and work with 12 or 24 recovery words. The browser recommends 24 for new wallets.

Create a wallet with recovery words on the website or in the Android app, then use the same wallet in both. Write the recovery words down in order and keep them offline and private. Anyone with the words can spend from the wallet, and nobody can restore it for you if you lose them.

### On the website

1. Open <https://wrfcoin.com>, choose **Get started** from the menu, and select **Create or open a wallet** if shown. If the page offers a passkey first, open **Advanced: a wallet with a recovery phrase** for station rewards or forecasting.
2. Choose **Create New Wallet**, or **Import Recovery Phrase** if you already have a wallet from the app.
3. Set a **Browser password** (at least 8 characters) and confirm it. This password only encrypts the copy kept in this browser; it is not part of your recovery phrase and cannot recover the wallet if you lose the words.
4. **Back up your recovery words.** Choose **Generate Recovery Words** (or **Review Backup** if importing). Write down every word in order, choose **I have written down my words**, type the words into **Verify your backup**, tick **I have stored my recovery words safely outside this browser.**, and continue.
5. Choose **Save and Connect Wallet**. Next time, **Unlock Wallet** with your browser password.

Clearing the browser's site data removes the browser copy. That is fine as long as you have your words: import them again.

### In the Android app

The app holds a wallet and turns a phone with a barometer into a weather station. The signed Android APK is available on [wrfcoin.com/downloads](https://wrfcoin.com/downloads). Check its SHA-256 checksum against the one shown on that page before installing. See [Get the software](downloads.md#verify-what-you-download) for instructions.

1. Open **Wallet → Create Wallet → Generate Wallet**. Write down all the recovery words in order, tap **I've written it down**, complete the word checks, then **Complete Setup**.
2. If you already have a wallet, choose **Import / Restore Wallet** and check that the restored address matches the one you saved.
3. Approve wallet requests locally with your fingerprint or PIN when the app asks.

Do not uninstall the app, or clear the browser, until the recovery words and the address are written down.

### Post-quantum account upgrade: check eligibility first

Once the chain enables hybrid signing, the wallet page on the website offers **Upgrade to Post-Quantum** for wallets with recovery words. Eligible wallets can choose to upgrade. Withdraw any node bond first. Wait if you own a station or are due to receive one through a pending recovery. Upgraded wallets cannot receive stations yet.

The upgrade cannot be undone. Afterwards the account signs with two keys, and both come from the same recovery words, so it is not a second backup. Before you upgrade, check that you can restore the wallet from your written words.

## 2. Get test tokens from the faucet

If the faucet is funded, you can claim testnet WRF to try transactions. Follow the limits and cooldown shown by the faucet. Check your wallet for confirmation if a request is pending.

- **Website, passkey wallet:** open **Passkey wallet** from the menu (or **Wallet** → your passkey wallet, at <https://wrfcoin.com/wallet/passkey>) and choose **Get test coins** there. You do not need a second wallet.
- **Website, wallet with recovery words:** open **Get started** from the menu, select **Create or open a wallet** if shown, continue to **Fund Your Wallet** (the testnet faucet), answer the verification challenge, and claim. **Tokens Claimed!** confirms that the request was accepted.
- **Android app:** open **Wallet → Get Testnet Tokens**, check that **Tokens will be sent to** shows your own address, tap **Request Testnet Tokens**, answer the challenge, then **Claim Tokens** once.

If the full transaction hash is shown, keep it private (do not post it in public issues). If the page says the faucet is not funded, or a claim is pending or in cooldown, wait rather than claiming again.

## 3. Receive and send WRF

Open **Wallet** from the website menu (or the wallet screen in the app).

- **Receive.** The page shows **Your WRFCoin address** with a QR code and a **Copy address** button. Give that address to whoever is sending to you. Addresses look like `0x` followed by 40 hex characters.
- **Balance and earnings.** The wallet page shows your balance, reward totals (**Weather pending**, **Weather paid**, **Total earned**) and recent activity. A pending reward has not been paid yet.
- **Send.** Choose **Send WRF**, enter the recipient's address and the amount, choose **Review transfer**, enter your wallet password for this send, and choose **Confirm & Send**. The page then reports *Submitted; settlement is not yet confirmed*: the transfer is on its way, and your balance updates once the chain includes it.

Transfers are transparent (sender, recipient and amount are visible on chain) and cannot be reversed. Check the full address, character by character, and use small test amounts first. Always ask the recipient for the address shown on their own wallet page: an address copied from an older record may be a legacy receive-only address that can no longer send.

## 4. Connect a weather station

There are two ways to contribute weather data today.

### A phone as a station (Android app)

Collecting needs a phone with a barometer. On a phone without one you can still use the wallet.

1. In the app, open **Collect**. If a card asks for your consent, tap **Review**, enable sensor and approximate-location consent, and grant the location permission Android asks for. If there is no such card, consent is already given: go to the next step.
2. Turn on the switch on the **Collection Paused** card. Its title then starts with **Collecting**. Tap **Collect Now** for a first reading and approve the wallet request.
3. **Sync Progress & Rewards** shows readings synced to the network. Registration, upload, acceptance, attestation and payment are separate stages; a synced reading has not necessarily earned anything yet.

The registrar automatically registers eligible new phone stations on chain after a hold. Check the registration status in the app. The app removes readings collected before activation. Keep the phone connected so new readings can sync once the station is active.

### An Ambient Weather station (website)

1. Open **Get started → Connect a station** (or **Connect a station** from the menu, if shown), with your wallet unlocked.
2. Choose the **Ambient Weather** provider and enter your **Ambient API Key** and **Ambient Application Key** in that form only. Never paste them into an issue, a chat or an email. The page reports **Your keys are valid.** when they verify.
3. If your Ambient account has more than one station, the page lists each one with its name and MAC address: pick the one to connect. Check the device name and MAC on the next step, give the station a public name with no personal details, and choose **Confirm & register**. Keep the station ID. A station listed without a MAC cannot be connected, and one already registered by another wallet is refused.
4. The station page then shows reward progress: observations received, attested, and rewarded.

The project registers website stations on chain in batches. Your station becomes eligible to earn after on-chain registration.

Station readings, quality and earnings are public. Anyone can see a registered station on the **Weather map** and **Explore** pages, identified by its public alias (`st_` plus 12 hex characters) with its coordinates rounded to 0.1 degrees. Choose a neutral station name.

Other station brands and radio (RTL-SDR) receivers are not part of the self-service flow yet. If you have one, say so in a [feature request](https://github.com/wrfcoin/testnet-support/issues/new/choose).

### How rewards work

The chain pays for observations it can verify. A reading is accepted, attested by the network's oracle attesters, scored for quality, and then rewarded; each stage is reported separately on the wallet and station pages. Registering a station, or syncing a reading, is not a payment. The chain can penalize a contributor who repeatedly submits low-quality data.

## 5. Look around

Everything on these pages is readable without a wallet:

- **Weather map:** stations and coverage on a map.
- **Explore** and **Block explorer:** stations, the latest blocks and network activity.
- **Search:** find a block, transaction, address or station.
- **Leaderboard:** top contributors and what they have earned on chain.
- **Governance** shows testnet proposals.
- **Forecast:** current conditions and a 7-day forecast for a place.

When browser submissions are open, use your wallet with recovery words to [make a practice forecast](https://wrfcoin.com/forecast/new). Practice forecasts are unpaid. See [Forecasting on the testnet](forecasting.md#in-the-browser-practice-forecast).

The **Terms**, **Privacy**, **API terms** and **Security** pages, linked from the bottom of the home page, are the rules of the testnet. Read them before you depend on anything here.

## 6. Running a node

You do **not** need a node to hold a wallet or connect a station. Node operators run a **sync-only full node**: it syncs from genesis by default (a matching snapshot is optional), follows the chain from the network's peers, keeps a full copy of the blocks, serves a local API, and can submit transactions. It does not produce blocks; block production on the testnet is done by the team's registered producer nodes, so a sync node cannot fork the network and has no signing keys to protect.

On **Windows**, get the preview installer offered on [wrfcoin.com/downloads](https://wrfcoin.com/downloads), for 64-bit Windows 10 or 11, and follow the [Windows walkthrough](https://github.com/wrfcoin/frontend/blob/main/docs/windows-testnet-join.md). It runs without WSL, Docker or administrator rights. The installer is unsigned, so SmartScreen warns before it runs. [Check the SHA-256](downloads.md#verify-what-you-download) before opening it.

On **Linux or macOS**, use a computer that stays on with about 8 GB of RAM and Docker with Compose v2. Follow the [sync-node join guide](https://github.com/wrfcoin/infra/blob/main/testnet/JOIN_TESTNET.md). The first build takes 10 to 40 minutes.

Running a sync node earns no testnet WRF. Check that your node reports chain ID **888** and genesis hash `0x553a3758386d9631037d7469686acb4a121ced81dcf5cde256e2d05667c5f332`.

The public bootstrap is `/dns4/seed.wrfcoin.com/tcp/9000/p2p/12D3KooWMM7ukbQrn4BH2SjSNvyvAW2SaKUkHmDRng9KnifgYeWr` (check `testnet/cut-pins.env` in `wrfcoin/infra` if updated). Verify the published chain 888 pins before joining. For peering trouble or an operator-provided fallback, open a **Node problem** issue in [wrfcoin/testnet-support](https://github.com/wrfcoin/testnet-support/issues/new/choose). A snapshot is optional; verify its chain, genesis and manifest before use.

### See what your node is doing

Today, inspect the local chain summary from the computer running your node
(with `curl` and `jq` installed):

```bash
curl -s localhost:8556/network/info | jq
```

Compare the reported chain identity with your current join instructions. Watch
height and sync state over successive readings; a positive peer count alone
does not establish that the node has caught up.

Your node also serves a browser dashboard at
`http://127.0.0.1:8556/dashboard`, on the same computer. It is in core4 main and
in the Windows preview installer; a Docker node serves it once its locally built
image includes it. On Windows, **Start → WRFCoin Node** (or **WRFCoin Node Status**)
passes the operator token for the Host panel in the address fragment. Read
[what each panel means](node-status.md), including where to find that token on
Windows if you open the address directly.

For Prometheus, the node exposes `GET /metrics` on its local API, subject to its
configured access controls. Keep that API local; do not expose it publicly to
view the dashboard.

## 7. Where to get help

Check the network label first. If it is missing or the wallet and receipt show different networks, stop. Check activity on the original network. Testnet balances stay on Testnet. An unavailable balance is unknown.

| What you see | What to do |
| --- | --- |
| Missing receipt or pending transfer | Keep any confirmation privately and refresh activity. Inclusion can precede finality. Do not send again while the outcome is unknown. |
| Pending upload | Check the last accepted reading and the station connection. Registration, upload, acceptance and any credit are separate. Leave the registration in place. |
| Failed action | Identify which step failed. Check history and the error code before retrying. A failed status check leaves the original outcome unknown. Retry only after confirming rejection and correcting the cause. |

- Use the [public Testnet tracker](https://github.com/wrfcoin/testnet-support/issues/new/choose) for general Testnet issues only. Mainnet support is unconfirmed. Share only the network, app version, approximate time, affected screen and a non-sensitive error code. Omit addresses, receipts, transaction hashes, station IDs and screenshots from public issues.
- **Security problems:** email **security@wrfcoin.com** instead of opening a public issue. The policy is at <https://wrfcoin.com/security>. No bug bounty is promised.
- **Documentation:** [wrfcoin/docs](https://github.com/wrfcoin/docs), starting with [Implementation status](../STATUS.md) for what is implemented, partial and planned.

**Never share** your recovery words, private keys, passwords, PINs, authentication codes, station credentials, access tokens, precise location, or screenshots that show any of these. Nobody who is helping you needs them.

## What "unavailable" means

If a page shows *unavailable*, *pending*, *loading* or a blank value, the site does not have confirmed data for that item right now. It does not mean your balance is zero or that an operation failed. Refresh the status only. Do not create a second wallet or repeat a pending claim to work around it.

---

*Last reviewed 2026-12-29 against merged public docs, frontend and infra sources (not a live-network check). See the [status matrix](../STATUS.md) for implementation status.*
