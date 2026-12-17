# Clinical AI Research Council — offline prototype

Author: Ahmed Alaqab. Experimental Python research-workflow software, not a clinical AI
system. This distribution has no LLM provider adapter, API calls or clinical-data reader.

## Purpose and methods

`council_v5.py` compiles a three-node LangGraph: deterministic mentor planning, engineering
tasks and rule-based audit. It produces HOLD for the expected unverified state and FAIL
when declared invariants are contradicted. Nine embedded tests cover state traceability,
tampering and graph execution. These templates do not evaluate the scientific merit of
arbitrary questions and do not establish causal readiness, data access or scientific approval.

`statement_registry.py` adapts the historical V10 JSON-string collector. It extracts unique
string leaves of 35–12,000 characters through a bounded recursive traversal, records hashes
and leaves every candidate UNVERIFIED with empty reviewer/evidence fields. A string leaf is
not necessarily a scientific claim. Reference URLs are labels only and are not fetched.
Eight embedded checks test the generated artifacts; they are software checks, not independent
scientific verification. Earlier V3–V10 folders are versions of this one project.

## Setup and reproduction

Local verification uses Python 3.14.7 and LangGraph 1.2.16. Other combinations are unverified.
Use a separate environment if installing dependencies; the code does not install them:

```text
python -m pip install -r requirements.txt
python -B -m unittest council_v5.CouncilTests -v
python -B council_v5.py --output ../council-demo.json
python -B statement_registry.py --input examples/invented_review.json --output ../statement-demo
python -B -m unittest discover -s tests -v
```

Disable optional dependency tracing/telemetry and use no provider credentials for the offline
demo. The release tests clear provider/tracing variables and perform no external requests.
Outputs must be new and outside this repository; existing outputs are never overwritten.
Only deliberately invented text is included. The collector accepts a JSON file up to 1 MB;
its report can preserve sensitive source text and paths, so private input/output must remain local.

## Evidence and limits

See docs/VERIFICATION.md for actual executed checks. No clinical dataset, source authentication,
SQL execution, model training, literature validation, independent-human review or clinical
evaluation is claimed. Generated reports, source registries, private project configurations,
credential diagnostics, .env files and old Git history are excluded. Source hashes and changes
are recorded in SOURCE_PROVENANCE.json. The original files remain unchanged.

MIT license. Author/contact: Ahmed Alaqab through GitHub Issues. Cite the exact repository
commit with CITATION.cff. No DOI, clinical endorsement or peer-reviewed publication is claimed.

## Interpret the workflow state

A HOLD is an expected result when evidence is missing. Inspect the state trace to locate the unmet prerequisite. A FAIL calls for inspection of the contradicted invariant before another run. For the statement registry, compare hashes to trace extracted text back to the input. Matching text does not supply an independent reviewer or evidence of truth.

### Verify the downloaded files

In a fresh checkout, run this optional Python 3.9+ check from the repository root using the standard library. It compares listed files byte for byte, including line endings. It cannot authenticate the manifest itself or detect extra files. Compare the commit with the intended revision independently.

~~~python
from pathlib import Path
import hashlib, json

files = json.loads(Path("RELEASE_MANIFEST.json").read_text(encoding="utf-8"))["files"]
for item in files:
    path = Path(item["path"])
    if path.is_absolute() or ".." in path.parts or not path.is_file():
        raise SystemExit(f"Check path: {path}")
    data = path.read_bytes()
    if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit(f"Content differs: {path}")
print(f"Matched {len(files)} listed files")
~~~
