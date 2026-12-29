# Get the software

For the proposed forecaster workflow and its current limits, read [Forecasting on the testnet](forecasting.md).

Use WRFCoin on the web, run a sync node, or build from source. **This is a test
network: testnet WRF has no monetary value and balances may be reset.** Start
with the [public testnet quickstart](quickstart.md).

## Web wallet — no install

Open [wrfcoin.com](https://wrfcoin.com) in your browser to create or import a
wallet, request test tokens, and send or receive WRF. See the
[wallet steps](quickstart.md#1-get-a-wallet). Keep your recovery words offline
and private.

## Windows node — preview installer

The Windows node preview is a native installer for 64-bit Windows 10 and 11:
one file, no WSL, no Docker and no administrator rights. It runs a sync-only
node on the chain 888 testnet and opens the node's own dashboard at
`http://127.0.0.1:8556/dashboard`. Get the current approved preview from [wrfcoin.com/downloads](https://wrfcoin.com/downloads),
which shows its current release tag, version, filename and SHA-256. Always use
the build shown on the live page. Check the hash (see
[Verify what you download](#verify-what-you-download)), then run it. If the page
says the installer is unavailable or paused, wait; don't substitute an older
preview.

It is a testnet preview and the installer is **not code-signed**, so Windows
SmartScreen warns before it runs and Microsoft Defender may flag it. A matching
hash proves this is the file we published, not that it is harmless. If the hash
matched, choose **More info**, then **Run anyway**. If Defender quarantines it,
leave it there: **do not add an antivirus exclusion or turn Defender off**.
Update Defender, download again and check the hash. If it is still flagged, wait
for a newer build. Windows is not yet a validated join platform. Read the
[Windows node guide](https://github.com/wrfcoin/core4/blob/main/docs/operator/windows-node.md)
for install, stop, update and uninstall steps.

## Sync node — Docker on Linux and macOS

A sync-only full node follows the testnet chain and serves a local API. It does
not produce blocks. You need git, Docker with Compose v2, and the
[infra](https://github.com/wrfcoin/infra) and
[core4](https://github.com/wrfcoin/core4) repositories. WRFCoin node images are
built locally; no prebuilt WRFCoin registry image is offered.

The platform table below is taken from
[`infra/testnet/JOIN_TESTNET.md`](https://github.com/wrfcoin/infra/blob/main/testnet/JOIN_TESTNET.md),
with an explicit Windows entry because that guide does not list Windows.
Linux x86_64 is validated; Intel Mac is supported; Apple Silicon has a native
build path but an end-to-end join is not yet validated.

| Platform | Status | Notes |
|----------|--------|-------|
| **Linux x86_64** | ✅ Supported | Builds natively. |
| **Intel Mac (x86_64)** | ✅ Supported | Builds natively. |
| **Apple Silicon (M1/M2/M3, arm64)** | **Native build, join still unvalidated end-to-end** | The image builds **natively on arm64** — no emulation, no opt-in, same command as everyone else (infra#763). Optionally run `bash join-testnet-sync-node.sh --preflight` first: it refuses unless Docker actually runs a native `aarch64` container, without generating `.env` or starting services. Emulation remains available as `--emulate` if a native build ever fails. Run this from a **native arm64 terminal** — a Rosetta shell reports `x86_64` and would build the slow emulated image; the script detects that and stops. |
| **Windows** | **Preview installer** | Use the native [Windows preview installer](#windows-node--preview-installer), not this Docker route. WSL2 / Docker Desktop is not a supported Windows route. |

Joining needs no invite, account or port forwarding: a sync-only node dials the
public seed `/dns4/seed.wrfcoin.com/tcp/9000/p2p/12D3KooWMM7ukbQrn4BH2SjSNvyvAW2SaKUkHmDRng9KnifgYeWr`
and syncs from genesis (a snapshot is optional). Follow the [node operator quickstart](quickstart.md#6-running-a-node)
and the join guide. If peering fails, open a **Node problem** issue in
[testnet support](https://github.com/wrfcoin/testnet-support/issues/new/choose).

## Node dashboard

Every node built from current core4 serves its own dashboard at
`http://127.0.0.1:8556/dashboard`: chain height, sync state, peers, host load and
version. The Windows preview installer includes it and opens it from the Start
menu. A Docker node serves it once its locally built image includes the
dashboard (core4 main does). Read [what each panel means](node-status.md). From
a terminal you can also read the chain summary:

```bash
curl http://127.0.0.1:8556/network/info
```

## Android APK

Download the Android app from [wrfcoin.com/downloads](https://wrfcoin.com/downloads).
The page shows the APK's version, size, SHA-256 and the certificate it is signed
with. Check the hash before installing (see
[Verify what you download](#verify-what-you-download)). If the page says the APK
is unavailable, use the web wallet; don't install an older build from elsewhere.

The app provides the wallet and phone-as-a-station flow described in the
[quickstart](quickstart.md#in-the-android-app).

<a id="command-line-wallet--source-only"></a>
## Command-line wallet

On Windows, the preview node installer also installs `wrfcoin.exe` at its
default install path (`%LOCALAPPDATA%\Programs\WRFCoin Node\wrfcoin.exe`). On
Linux and macOS, build the CLI from the [core4 source](https://github.com/wrfcoin/core4),
using its Rust toolchain instructions. From the core4 repository root:

```bash
cargo build --release -p wrfcoin_cli
```

No prebuilt Linux or macOS CLI binary is offered on this page. Follow the
repository's CLI instructions and set `WRFCOIN_CHAIN_ID=888` and
`WRFCOIN_NETWORK_ID=testnet` for the public testnet before sending.

## Weather stations

- **Ambient Weather:** connect through the website's **Connect a station** flow;
  see the [station quickstart](quickstart.md#an-ambient-weather-station-website).
  Enter provider credentials only in that form, never in a public issue.
- **Phone as a station** uses the Android app. Follow the
  [phone steps](quickstart.md#a-phone-as-a-station-android-app).
- **Radio receivers (`rtl_433`):** experimental; not part of the website's
  self-service station connection flow.

A registered station or uploaded observation is not proof of a reward payment.

## For developers

Browse the [WRFCoin repositories](https://github.com/wrfcoin), including
[core4](https://github.com/wrfcoin/core4),
[backend](https://github.com/wrfcoin/backend),
[frontend](https://github.com/wrfcoin/frontend) and
[mobile](https://github.com/wrfcoin/mobile). Follow each repository's build and
contribution instructions. The node exposes Prometheus metrics at `GET /metrics`
on its local API; use your node's configured access controls.

See [contributing](../CONTRIBUTING.md) and the [implementation status](../STATUS.md)
for documentation and capability boundaries.

## Verify what you download

For the Android APK and Windows installer, compare the file's SHA-256 with the
value shown on [wrfcoin.com/downloads](https://wrfcoin.com/downloads) (or in
[wrfcoin.com/downloads/SHA256SUMS](https://wrfcoin.com/downloads/SHA256SUMS)).

To check **one downloaded file**, replace the quoted example filename with the
exact name you downloaded and compare the full output with the published hash:

```bash
# Linux
sha256sum "wrfcoin-app.apk"

# macOS
shasum -a 256 "wrfcoin-app.apk"
```

```powershell
# Windows (PowerShell)
Get-FileHash "wrfcoin-node-setup.exe" -Algorithm SHA256
```

```cmd
:: Windows (Command Prompt)
certutil -hashfile "wrfcoin-node-setup.exe" SHA256
```

Use `-c SHA256SUMS` only when **every file listed in `SHA256SUMS`** is in the
same folder (missing files cause an error):

```bash
# Linux (all listed files present)
sha256sum -c SHA256SUMS

# macOS (all listed files present)
shasum -a 256 -c SHA256SUMS
```

A matching hash checks bytes against the trusted checksum; it does not by itself
establish who signed an APK. Use the signer information published with the
release as well.

For a node, follow the join guide's source and snapshot verification steps.
WRFCoin publishes no prebuilt node images to container registries; the node
image is built locally from source. This does not mean the build avoids upstream
base images or dependency downloads. Do not substitute sample hashes or a
mockup's manifest for published release evidence. A signed download manifest is
not advertised as available here.

If a checksum differs or a download seems suspicious, stop and email
**security@wrfcoin.com**; see the [security policy](https://wrfcoin.com/security).

*Linux and macOS platform status comes from the join guide. Reviewed 2026-12-29 against merged public sources and the 2026-12-21 manifest snapshot (not a live-network check).*
