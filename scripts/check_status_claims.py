#!/usr/bin/env python3
"""Guard public documentation against known stale capability claims."""

from __future__ import annotations

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = {
    "STATUS.md": ("IMPLEMENTED", "PARTIAL", "PLANNED", "NOT OFFERED"),
    "whitepaper/06-tech-stack.md": (
        "SLIP-0010",
        "secp256k1 addresses are receive-only",
        "libp2p",
        "both an Ed25519 and an ML-DSA signature",
        "Ordinary transfers are public",
    ),
    "whitepaper/07-roadmap.md": ("public join path is **PARTIAL**", "SHA3-256"),
    "whitepaper/04-consensus.md": ("## PARTIAL: slashing",),
    "wiki/implementation/tech-stack.md": ("both an Ed25519 and an ML-DSA signature", "Ordinary transfers are public"),
    "testnet/quickstart.md": ("The upgrade cannot be undone", "not a second backup"),
}
PROHIBITED = {
    "testnet/quickstart.md": ("same 12 recovery words", "12-word wallet", "the 12 words", "the 12 recovery words"),
    "STATUS.md": ("Bech32", "Design intent only. The representation work"),
    "whitepaper/04-consensus.md": ("validator or contributor stake is currently at\nrisk",),
    "whitepaper/05-tokenomics.md": ("Bad behavior is slashed.",),
    "whitepaper/06-tech-stack.md": ("same 12 recovery words", "Bech32", "Post-quantum cryptography, active L2s", "Post-quantum schemes\nremain under evaluation"),
    "wiki/implementation/tech-stack.md": ("Post-quantum cryptography, active L2s",),
    "whitepaper/07-roadmap.md": ("minimal TCP; libp2p planned", "**Testnet target:**", "Bech32"),
    "wiki/index.md": ("qmd query", "qmd search", "qmd get"),
}


PUBLIC_DOC_FILES = ("STATUS.md", "README.md")
PUBLIC_DOC_DIRS = ("whitepaper", "testnet", "launch")
PUBLIC_DOC_RECURSIVE_DIRS = ("wiki",)
GLOBAL_PROHIBITED = (
    ("quantum assurance", re.compile(r"\b(?:wrfcoin|the chain) is quantum[- ](?:safe|resistant)\b", re.I)),
    ("Mainnet is live", re.compile(r"\bmainnet is live\b", re.I)),
    ("FIPS validated", re.compile(r"\bfips[- ]validated\b", re.I)),
    ("quantum-safe blockchain", re.compile(r"\bquantum[- ]safe blockchain\b", re.IGNORECASE)),
    ("quantum-resistant blockchain", re.compile(r"\bquantum[- ]resistant blockchain\b", re.IGNORECASE)),
    ("post-quantum blockchain", re.compile(r"\bpost[- ]quantum blockchain\b", re.IGNORECASE)),
    ("FIPS 140-3 validated", re.compile(r"\bfips 140[- ]3 validated\b", re.IGNORECASE)),
    ("FIPS-certified", re.compile(r"\bfips[- ]certified\b", re.IGNORECASE)),
    ("NIST-certified post-quantum", re.compile(r"\bnist[- ]certified post[- ]quantum\b", re.IGNORECASE)),
    ("HSM-protected post-quantum", re.compile(r"\bhsm[- ]protected post[- ]quantum\b", re.IGNORECASE)),
    ("hardware HSM post-quantum keys", re.compile(r"\bhardware hsm post[- ]quantum keys\b", re.IGNORECASE)),
    ("post-quantum weather station ownership", re.compile(r"\bpost[- ]quantum weather station ownership\b", re.IGNORECASE)),
    ("post-quantum P2P encryption", re.compile(r"\bpost[- ]quantum p2p encryption\b", re.IGNORECASE)),
    (
        "accuracy-scored on-chain forecast payouts are live",
        re.compile(r"\baccuracy[- ]scored on[- ]chain forecast payouts are live\b", re.IGNORECASE),
    ),
    ("Mainnet v1 is audited", re.compile(r"\bmainnet v1 is audited\b", re.IGNORECASE)),
    ("Mainnet has launched", re.compile(r"\bmainnet has launched\b", re.IGNORECASE)),
)


def public_docs(root: Path) -> list[Path]:
    paths: set[Path] = set()
    for rel in PUBLIC_DOC_FILES:
        candidate = root / rel
        if candidate.is_file():
            paths.add(candidate)
    for rel_dir in PUBLIC_DOC_DIRS:
        directory = root / rel_dir
        if directory.is_dir():
            paths.update(p for p in directory.glob("*.md") if p.is_file())
    for rel_dir in PUBLIC_DOC_RECURSIVE_DIRS:
        directory = root / rel_dir
        if directory.is_dir():
            paths.update(p for p in directory.rglob("*.md") if p.is_file())
    return sorted(paths)


# Match only an immediate denial. A denial elsewhere in the paragraph must
# never excuse a positive assertion, including a second copy of the same phrase.
DENIAL = re.compile(
    r"\b(?:is not(?: a)?|are not|no module is|we do not claim that) $", re.I
)


def check_tree(root: Path) -> list[str]:
    errors: list[str] = []
    for name, needles in REQUIRED.items():
        text = (root / name).read_text(encoding="utf-8")
        for needle in needles:
            if needle not in text:
                errors.append(f"{name}: missing required truth marker: {needle}")
    for name, needles in PROHIBITED.items():
        text = (root / name).read_text(encoding="utf-8")
        for needle in needles:
            if needle in text:
                errors.append(f"{name}: stale unqualified claim survives: {needle}")
    for path in public_docs(root):
        rel = path.relative_to(root).as_posix()
        normalized = re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))
        normalized = normalized.replace("**", "").replace("__", "")
        for label, pattern in GLOBAL_PROHIBITED:
            if any(not DENIAL.search(normalized[:m.start()]) for m in pattern.finditer(normalized)):
                errors.append(f"{rel}: prohibited unqualified public claim: {label}")
    return errors


def main() -> int:
    errors = check_tree(ROOT)
    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors))
        return 1
    print("documentation status claims OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
