from __future__ import annotations
import io, json, tempfile, unittest, zipfile
from pathlib import Path
from tools.prior_analysis_receipt import _StripAuthorizationRedirectHandler, _blob_sha, _sha256, expected_fingerprints, parse_report_archive, validate_live_fingerprints

class PriorAnalysisReceiptTests(unittest.TestCase):
    def make_archive(self, report):
        stream = io.BytesIO()
        fence = chr(96) * 3
        with zipfile.ZipFile(stream, "w") as bundle:
            bundle.writestr("retained.md", fence + "text\n" + json.dumps(report) + "\n" + fence)
        return stream.getvalue()

    def test_artifact_redirect_does_not_forward_github_bearer_token(self):
        import urllib.request
        request = urllib.request.Request("https://api.github.com/artifact", headers={"Authorization": "Bearer secret"})
        redirected = _StripAuthorizationRedirectHandler().redirect_request(
            request, None, 302, "Found", {}, "https://blob.example/artifact.zip"
        )
        self.assertFalse(redirected.has_header("Authorization"))

    def test_extracts_successful_report(self):
        report = {"status": "pass", "facts": 12}
        self.assertEqual(parse_report_archive(self.make_archive(report), "retained.md"), report)

    def test_rejects_non_successful_report(self):
        with self.assertRaisesRegex(ValueError, "successful"):
            parse_report_archive(self.make_archive({"status": "fail"}), "retained.md")

    def test_validates_all_fingerprint_families_and_detects_changes(self):
        files = {"spec.json": b"spec", "master.csv": b"master", "manifest.json": b"manifest", "evidence.json": b"evidence", "sandero.json": b"sandero"}
        report = {
            "exact_fact_ledger": {
                "spec_fingerprints": {"spec.json": {"sha256": _sha256(files["spec.json"]), "git_blob_sha": _blob_sha(files["spec.json"])}},
                "master_fingerprints": {"master.csv": {"sha256": _sha256(files["master.csv"]), "git_blob_sha": _blob_sha(files["master.csv"])}},
            },
            "current_master_input_fingerprints": [{"path": "manifest.json", "present": True, "sha256": _sha256(files["manifest.json"]), "git_blob_sha": _blob_sha(files["manifest.json"])}],
            "page_evidence_reconciliation": {"sources": [{"pages": [{"evidence_report_fingerprints": [{"path": "evidence.json", "sha256": _sha256(files["evidence.json"]), "git_blob_sha": _blob_sha(files["evidence.json"])}]}]}]},
        }
        receipt = {"fingerprint_source": {"sandero_price_import_spec": {"path": "sandero.json", "git_blob_sha": _blob_sha(files["sandero.json"])}}}
        expected = expected_fingerprints(report, receipt)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name, content in files.items():
                (root / name).write_bytes(content)
            self.assertEqual(validate_live_fingerprints(root, expected), [])
            (root / "master.csv").write_bytes(b"changed")
            self.assertEqual(len(validate_live_fingerprints(root, expected)), 2)

    def test_reports_missing_fingerprint_input(self):
        with tempfile.TemporaryDirectory() as temporary:
            self.assertEqual(validate_live_fingerprints(Path(temporary), {"missing": {"git_blob_sha": "abc"}}), ["missing: missing"])

if __name__ == "__main__":
    unittest.main()
