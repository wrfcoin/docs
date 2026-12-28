#!/usr/bin/env python3
"""Unit tests for scripts/check_status_claims.py."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "check_status_claims.py"
REPO_ROOT = SCRIPT_PATH.parent.parent


def load_module():
    spec = importlib.util.spec_from_file_location("check_status_claims", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["check_status_claims"] = module
    spec.loader.exec_module(module)
    return module


PROHIBITED_CASES = [
    ("STATUS.md", "WRFCoin is a quantum-safe blockchain."),
    ("README.md", "A Quantum-Resistant\n  Blockchain for weather data."),
    ("whitepaper/01-vision.md", "This post-quantum blockchain ships today."),
    ("testnet/facts.md", "All modules are FIPS 140-3 validated."),
    ("launch/2026-10-22-announcement.md", "Our node uses FIPS-certified libraries."),
    ("wiki/implementation/tech-stack.md", "Built with NIST-certified\tpost-quantum signing."),
    ("wiki/protocol/nested/security.md", "Operators run HSM-protected post-quantum validators."),
    ("whitepaper/06-tech-stack.md", "Default installs use hardware HSM post-quantum keys."),
    ("testnet/quickstart.md", "Includes post-quantum weather station ownership."),
    ("whitepaper/03-architecture.md", "Sessions use post-quantum P2P encryption."),
    ("testnet/forecasting.md", "Accuracy-scored on-chain forecast payouts are live."),
    ("launch/AUDIT_PREP_MAINNET_V1.md", "Mainnet v1 is audited."),
    ("README.md", "Mainnet has launched globally."),
]


def make_clean_tree(root: Path, mod) -> None:
    """Populate a minimal synthetic docs tree that satisfies REQUIRED."""
    for rel, needles in mod.REQUIRED.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("\n".join(needles) + "\n", encoding="utf-8")
    for rel in (
        "README.md",
        "whitepaper/01-vision.md",
        "whitepaper/03-architecture.md",
        "whitepaper/05-tokenomics.md",
        "testnet/facts.md",
        "testnet/forecasting.md",
        "launch/2026-10-22-announcement.md",
        "launch/AUDIT_PREP_MAINNET_V1.md",
        "wiki/index.md",
        "wiki/protocol/nested/security.md",
    ):
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            target.write_text("# Clean placeholder\n", encoding="utf-8")


class CheckStatusClaimsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = load_module()

    def test_repo_root_passes(self) -> None:
        self.assertEqual(self.mod.check_tree(REPO_ROOT), [])

    def test_clean_synthetic_tree_passes_with_accurate_caveats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_tree(root, self.mod)
            (root / "STATUS.md").write_text(
                (root / "STATUS.md").read_text(encoding="utf-8")
                + "\nMainnet v1 has not launched, and this page gives no date.\n"
                + "The chain as a whole is not quantum-resistant.\n"
                + "NIST FIPS 204 test vectors are not a FIPS validation or an independent audit.\n",
                encoding="utf-8",
            )
            self.assertEqual(self.mod.check_tree(root), [])

    def test_explicit_denials_are_local_to_one_claim(self) -> None:
        denials = (
            "WRFCoin is not FIPS 140-3 validated.",
            "No module is FIPS-certified.",
            "WRFCoin is not a post-quantum blockchain.",
            "We do not claim that Mainnet v1 is audited.",
        )
        claims = (
            "It is not only a post-quantum blockchain.",
            "The chain is quantum-resistant.",
            "WRFCoin is quantum-safe.",
            "FIPS validated.",
            "Mainnet is live.",
            "FIPS 140-3 **validated**.",
            "No module is FIPS-certified. That device is FIPS-certified.",
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_tree(root, self.mod)
            page = root / "README.md"
            original = page.read_text() if page.exists() else ""
            for line in denials + claims:
                with self.subTest(line=line):
                    page.write_text(original + "\n" + line)
                    self.assertEqual(bool(self.mod.check_tree(root)), line in claims)

    def test_prohibited_public_claims_are_rejected(self) -> None:
        for rel, bad_line in PROHIBITED_CASES:
            with self.subTest(path=rel, claim=bad_line):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    make_clean_tree(root, self.mod)
                    target = root / rel
                    target.parent.mkdir(parents=True, exist_ok=True)
                    existing = target.read_text(encoding="utf-8") if target.exists() else ""
                    target.write_text(existing + f"\n{bad_line}\n", encoding="utf-8")
                    errors = self.mod.check_tree(root)
                    self.assertTrue(
                        any(rel in err for err in errors),
                        f"Expected error referencing {rel} for {bad_line!r}, got {errors}",
                    )

    def test_existing_required_marker_check_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_tree(root, self.mod)
            (root / "STATUS.md").write_text("# Missing markers\n", encoding="utf-8")
            errors = self.mod.check_tree(root)
            self.assertTrue(any("STATUS.md: missing required truth marker:" in e for e in errors), errors)

    def test_existing_per_file_prohibited_check_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_clean_tree(root, self.mod)
            status = root / "STATUS.md"
            status.write_text(status.read_text(encoding="utf-8") + "\nBech32\n", encoding="utf-8")
            errors = self.mod.check_tree(root)
            self.assertTrue(
                any("STATUS.md: stale unqualified claim survives: Bech32" in e for e in errors),
                errors,
            )


if __name__ == "__main__":
    unittest.main()
