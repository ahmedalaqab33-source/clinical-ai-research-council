import json
import argparse
import hashlib
import pathlib
import datetime
import unittest
import sys

ROOT = pathlib.Path(__file__).resolve().parent

SOURCES = {
    "MIMIC_IV_DOCUMENTATION": {
        "url": "https://mimic.mit.edu/docs/iv/",
        "status": "REFERENCE_ONLY_NOT_VERIFIED"
    },
    "PHYSIONET_MIMIC_IV": {
        "url": "https://physionet.org/content/mimiciv/",
        "status": "REFERENCE_ONLY_NOT_VERIFIED"
    },
    "OHDSI_METHODS": {
        "url": "https://ohdsi.github.io/TheBookOfOhdsi/",
        "status": "REFERENCE_ONLY_NOT_VERIFIED"
    }
}

def file_hash(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def extract_strings(obj, location="$", depth=0):
    if depth > 30:
        return
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield from extract_strings(
                value, location + "." + str(key), depth + 1
            )
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            yield from extract_strings(
                value, location + "[" + str(index) + "]", depth + 1
            )
    elif isinstance(obj, str) and len(obj.strip()) >= 35:
        yield location, obj.strip()

def main():
    parser=argparse.ArgumentParser(description="Extract unverified JSON string candidates; no source verification")
    parser.add_argument("--input",type=pathlib.Path,required=True)
    parser.add_argument("--output",type=pathlib.Path,required=True)
    args=parser.parse_args();V9=args.input.resolve();OUT=args.output.resolve()
    if V9.suffix.lower()!=".json" or not V9.is_file() or V9.stat().st_size>1000000:
        parser.error("Explicit JSON input of at most 1 MB required")
    if OUT==ROOT or ROOT in OUT.parents:
        parser.error("Choose a new output directory outside the repository")
    print("=== CLINICAL AI RESEARCH COUNCIL V10 ===")

    print("\nSTEP 1/6: Load V9 report")
    if not V9.is_file():
        raise FileNotFoundError(V9)

    before = file_hash(V9)
    data = json.loads(V9.read_text(encoding="utf-8-sig"))
    OUT.mkdir(parents=True, exist_ok=False)

    print("V9 source SHA256:", before)

    print("\nSTEP 2/6: Extract candidate statements")
    claims = []
    seen = set()

    for location, statement in extract_strings(data):
        if len(statement) > 12000:
            continue

        digest = hashlib.sha256(
            statement.encode("utf-8")
        ).hexdigest()

        if digest in seen:
            continue

        seen.add(digest)

        claims.append({
            "claim_id": f"C{len(claims)+1:04d}",
            "json_location": location,
            "statement": statement,
            "sha256": digest,
            "verification_status": "UNVERIFIED",
            "source_id": None,
            "evidence_locator": None,
            "reviewer": None,
            "verification_method": None,
            "reviewed_at": None
        })

    print("Unique candidate strings:", len(claims))

    print("\nSTEP 3/6: Build evidence registry")

    registry = {
        "version": "V10",
        "created_utc": datetime.datetime.now(
            datetime.timezone.utc
        ).isoformat(),
        "source_file": str(V9),
        "source_sha256": before,
        "extraction_method": (
            "Unique JSON string leaves of at least 35 characters; "
            "requires scientific classification."
        ),
        "claims": claims,
        "reference_sources": SOURCES,
        "source_verification": "NOT_PERFORMED",
        "scientific_approval": False
    }

    registry_path = OUT / "evidence_registry.json"
    registry_path.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("Registry saved:", registry_path)

    print("\nSTEP 4/6: Scientific verification checklist")

    checklist = {
        "dataset_release": "Confirm exact MIMIC-IV version.",
        "database_schema": (
            "Inspect actual authorized tables and columns."
        ),
        "vancomycin_exposure": (
            "Verify medication identifiers, administration "
            "records, units and timestamps."
        ),
        "eligibility": (
            "Justify age, ICU/hospital stay and exposure criteria."
        ),
        "time_zero": (
            "Define index time before outcome ascertainment."
        ),
        "data_quality": (
            "Measure missingness, duplicates, temporal errors "
            "and inconsistent units."
        ),
        "causal_feasibility": (
            "Define estimand, confounders, positivity, "
            "exchangeability and sensitivity analyses."
        ),
        "evidence_verification": (
            "Record claim-specific source, exact passage, "
            "version, reviewer and verification date."
        )
    }

    checklist_path = OUT / "verification_checklist.json"
    checklist_path.write_text(
        json.dumps(checklist, indent=2),
        encoding="utf-8"
    )

    print("Checklist saved:", checklist_path)

    print("\nSTEP 5/6: Run independent safety tests")

    class V10Tests(unittest.TestCase):

        def test_01_source_exists(self):
            self.assertTrue(V9.is_file())

        def test_02_source_unchanged(self):
            self.assertEqual(before, file_hash(V9))

        def test_03_registry_exists(self):
            self.assertTrue(registry_path.is_file())

        def test_04_claims_unverified(self):
            self.assertTrue(all(
                c["verification_status"] == "UNVERIFIED"
                for c in claims
            ))

        def test_05_no_scientific_approval(self):
            self.assertFalse(registry["scientific_approval"])

        def test_06_sources_not_verified(self):
            self.assertTrue(all(
                s["status"] == "REFERENCE_ONLY_NOT_VERIFIED"
                for s in SOURCES.values()
            ))

        def test_07_checklist_exists(self):
            self.assertTrue(checklist_path.is_file())

        def test_08_hash_consistency(self):
            self.assertEqual(registry["source_sha256"], before)

    result = unittest.TextTestRunner(
        verbosity=2
    ).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(
            V10Tests
        )
    )

    if not result.wasSuccessful():
        raise RuntimeError("V10 safety tests failed")

    print("\nSTEP 6/6: Save final report")

    report = {
        "version": "V10",
        "technical_status": "PASS",
        "scientific_status": "HOLD",
        "scientific_approval": False,
        "unique_candidate_strings": len(claims),
        "verified_claims": 0,
        "unverified_claims": len(claims),
        "source_verification": "NOT_PERFORMED",
        "mimic_sql_executed": False,
        "api_calls": 0,
        "tests_passed": result.testsRun,
        "v9_source_sha256": before,
        "registry_file": str(registry_path),
        "checklist_file": str(checklist_path)
    }

    report_path = OUT / "council_v10_report.json"
    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\n=== V10 FINAL REPORT ===")
    print("Technical status: PASS")
    print("Scientific status: HOLD")
    print("Verified claims: 0")
    print("Candidate statements:", len(claims))
    print("Safety tests:", result.testsRun)
    print("Source verification: NOT PERFORMED")
    print("MIMIC-IV SQL executed: NO")
    print("Previous V9 report unchanged: YES")
    print("Saved:", report_path)

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("V10 FAILED:", type(exc).__name__, str(exc))
        sys.exit(1)