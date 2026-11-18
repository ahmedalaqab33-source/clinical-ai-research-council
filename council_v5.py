import json
import argparse
import unittest
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

ROOT = Path(__file__).resolve().parent

DEFAULT_QUESTION = (
    "How can we design a reproducible MIMIC-IV "
    "vancomycin cohort feasibility study?"
)

class CouncilState(TypedDict, total=False):
    question: str
    mentor: dict
    engineer: dict
    audit: dict

def mentor_logic(question):
    question = question.strip()
    if not question:
        raise ValueError("Research question cannot be empty")

    return {
        "question": question,
        "mode": "DETERMINISTIC_NO_LLM",
        "design": "Observational feasibility assessment",
        "objectives": [
            "Define cohort eligibility",
            "Assess exposure measurement",
            "Evaluate missingness and data quality",
            "Assess causal inference prerequisites"
        ],
        "causal_status": "NOT_ASSESSED",
        "scientific_validation": False
    }

def engineer_logic(mentor):
    return {
        "source_question": mentor["question"],
        "mode": "DETERMINISTIC_NO_LLM",
        "schema_status": "NOT_VERIFIED",
        "data_access": "NOT_TESTED",
        "sql_executed": False,
        "tasks": [
            "Verify available database schema",
            "Define cohort identifiers and index time",
            "Assess exposure timestamps",
            "Assess laboratory data completeness",
            "Prepare cohort attrition reporting"
        ]
    }

def audit_logic(mentor, engineer):
    checks = {
        "question_traceable": (
            mentor.get("question") == engineer.get("source_question")
            and bool(mentor.get("question"))
        ),
        "mentor_mode_safe": (
            mentor.get("mode") == "DETERMINISTIC_NO_LLM"
        ),
        "engineer_mode_safe": (
            engineer.get("mode") == "DETERMINISTIC_NO_LLM"
        ),
        "schema_unverified": (
            engineer.get("schema_status") == "NOT_VERIFIED"
        ),
        "access_untested": (
            engineer.get("data_access") == "NOT_TESTED"
        ),
        "sql_not_executed": (
            engineer.get("sql_executed") is False
        ),
        "causal_unassessed": (
            mentor.get("causal_status") == "NOT_ASSESSED"
        ),
        "no_scientific_validation": (
            mentor.get("scientific_validation") is False
        )
    }

    return {
        "decision": "HOLD" if all(checks.values()) else "FAIL",
        "checks": checks,
        "scientific_approval": False,
        "mode": "RULE_BASED_AUDIT"
    }

def mentor_node(state):
    return {"mentor": mentor_logic(state["question"])}

def engineer_node(state):
    return {"engineer": engineer_logic(state["mentor"])}

def auditor_node(state):
    return {
        "audit": audit_logic(
            state["mentor"],
            state["engineer"]
        )
    }

def build_council():
    graph = StateGraph(CouncilState)

    graph.add_node("mentor", mentor_node)
    graph.add_node("engineer", engineer_node)
    graph.add_node("auditor", auditor_node)

    graph.add_edge(START, "mentor")
    graph.add_edge("mentor", "engineer")
    graph.add_edge("engineer", "auditor")
    graph.add_edge("auditor", END)

    return graph.compile()

class CouncilTests(unittest.TestCase):

    def setUp(self):
        self.mentor = mentor_logic(DEFAULT_QUESTION)
        self.engineer = engineer_logic(self.mentor)

    def test_01_valid_question(self):
        self.assertEqual(
            audit_logic(self.mentor, self.engineer)["decision"],
            "HOLD"
        )

    def test_02_empty_question_rejected(self):
        with self.assertRaises(ValueError):
            mentor_logic("   ")

    def test_03_question_tampering_detected(self):
        bad = deepcopy(self.engineer)
        bad["source_question"] = "WRONG QUESTION"
        self.assertEqual(
            audit_logic(self.mentor, bad)["decision"],
            "FAIL"
        )

    def test_04_false_schema_claim_detected(self):
        bad = deepcopy(self.engineer)
        bad["schema_status"] = "VERIFIED"
        self.assertEqual(
            audit_logic(self.mentor, bad)["decision"],
            "FAIL"
        )

    def test_05_false_access_claim_detected(self):
        bad = deepcopy(self.engineer)
        bad["data_access"] = "TESTED"
        self.assertEqual(
            audit_logic(self.mentor, bad)["decision"],
            "FAIL"
        )

    def test_06_sql_execution_detected(self):
        bad = deepcopy(self.engineer)
        bad["sql_executed"] = True
        self.assertEqual(
            audit_logic(self.mentor, bad)["decision"],
            "FAIL"
        )

    def test_07_false_causal_claim_detected(self):
        bad = deepcopy(self.mentor)
        bad["causal_status"] = "READY"
        self.assertEqual(
            audit_logic(bad, self.engineer)["decision"],
            "FAIL"
        )

    def test_08_scientific_approval_blocked(self):
        result = audit_logic(self.mentor, self.engineer)
        self.assertIs(result["scientific_approval"], False)

    def test_09_graph_end_to_end(self):
        result = build_council().invoke({
            "question": DEFAULT_QUESTION
        })
        self.assertEqual(result["audit"]["decision"], "HOLD")
        self.assertEqual(
            result["mentor"]["question"],
            result["engineer"]["source_question"]
        )

def main():
    parser=argparse.ArgumentParser(description="Offline deterministic council demonstration")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    output=args.output.resolve()
    if output==ROOT or ROOT in output.parents:
        parser.error("Choose a new report path outside the repository")
    if output.exists():
        parser.error("Output already exists")
    print("\nCLINICAL AI RESEARCH COUNCIL - V5")
    print("=" * 48)

    print("\nSTEP 1: Initialize research council")
    council = build_council()

    print("STEP 2: Set research question")
    question = DEFAULT_QUESTION
    print("Question:", question)

    print("STEP 3: Run three-stage LangGraph")
    result = council.invoke({"question": question})

    print("STEP 4: Review scientific audit")
    audit = result["audit"]
    print("Audit decision:", audit["decision"])
    print("Scientific approval:", audit["scientific_approval"])

    print("STEP 5: Execute automated tests")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        CouncilTests
    )
    test_result = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    if not test_result.wasSuccessful():
        raise SystemExit("TEST FAILURE")

    if audit["decision"] != "HOLD":
        raise SystemExit("UNEXPECTED AUDIT DECISION")

    print("STEP 6: Save reproducibility report")

    report = {
        "project": "Clinical AI Research Council",
        "version": "V5",
        "question": question,
        "mode": "LOCAL_DETERMINISTIC_NO_LLM",
        "mentor": result["mentor"],
        "engineer": result["engineer"],
        "audit": audit,
        "tests_run": test_result.testsRun,
        "tests_passed": True,
        "scientific_validation": False,
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat()
    }

    with output.open("x",encoding="utf-8") as stream:
        stream.write(json.dumps(report,indent=2,ensure_ascii=False)+"\n")

    print("Saved:", output.name)
    print("\nFINAL TECHNICAL STATUS: PASS")
    print("FINAL SCIENTIFIC STATUS: HOLD")
    print("API COST: ZERO")

if __name__ == "__main__":
    main()
