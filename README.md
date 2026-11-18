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
