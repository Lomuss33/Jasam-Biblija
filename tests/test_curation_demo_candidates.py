from __future__ import annotations

import tempfile
from pathlib import Path
from unittest.mock import patch

from jeb import historical_demo, historical_pipeline, knowledge_curation
from jeb.core import JebError, native_path, validate_schema
from tests.support import WorkspaceTest


class CurationDemoAndSchemaTests(WorkspaceTest):
    def test_historical_demo_uses_native_path_and_single_initial_status_poll(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "demo"
            with (
                patch("jeb.historical_demo.native_path", wraps=native_path) as wrapped_native,
                patch(
                    "jeb.historical_demo.pipeline_status",
                    wraps=historical_pipeline.pipeline_status,
                ) as wrapped_status,
            ):
                result = historical_demo.create_demo(destination, synthetic=True)
            self.assertEqual(wrapped_status.call_count, 1)
            self.assertGreaterEqual(wrapped_native.call_count, 2)
            self.assertEqual(result["dossier"]["entities_total"], 1)

    def test_curation_rejects_differently_cased_sibling_directory_cross_platform(self):
        curation_dir = self.project.path("data/knowledge-curation/Case-Action")
        curation_dir.mkdir(parents=True)
        decision = {
            "schema_version": "1.0",
            "action_id": "case-action",
            "source_id": self.source_id,
            "policy_sha256": self.project.policy_hash(),
            "reviewer_id": "synthetic-owner",
            "reviewer_role": "owner",
            "human_attestation": True,
            "reviewed_at": "2026-11-28",
            "items": [
                {
                    "kind": "withdraw",
                    "target": {
                        "record_id": "missing-id",
                        "record_sha256": "0" * 64,
                        "approval_sha256": "1" * 64,
                        "provenance_sha256": None,
                    },
                    "supersedes": None,
                    "rationale": "Synthetic test action",
                    "checks": sorted(knowledge_curation.CHECKS["withdraw"]),
                }
            ],
        }
        with self.assertRaisesRegex(JebError, "different filename casing"):
            knowledge_curation.validate_decisions(self.project, decision)

    def test_narrative_decision_schema_rejects_blank_ids_and_wrong_check_counts(self):
        base = {
            "schema_version": "1.0",
            "review_id": "narr-rev-1",
            "packet_id": "narr-pkt-1",
            "response_sha256": "a" * 64,
            "context_sha256": "b" * 64,
            "reviewer_id": "owner-1",
            "reviewer_role": "owner",
            "human_attestation": True,
            "reviewed_at": "2026-11-28",
            "items": [
                {
                    "target_id": "node-1",
                    "target_sha256": "c" * 64,
                    "state": "approved",
                    "rationale": "Verified in synthetic test.",
                    "checks": [
                        "meaning_and_roles_checked",
                        "support_inspected",
                        "category_and_uncertainty_checked",
                        "contribution_rights_checked",
                        "attribution_checked",
                    ],
                }
            ],
        }
        validate_schema("narrative-review-decisions", base)

        for mutation in (
            lambda v: v.update(reviewer_id="   \t"),
            lambda v: v["items"][0].update(target_id="   \n"),
            lambda v: v["items"][0]["checks"].pop(),
        ):
            bad = {
                **base,
                "items": [{**base["items"][0], "checks": list(base["items"][0]["checks"])}],
            }
            mutation(bad)
            with self.subTest(bad=bad), self.assertRaisesRegex(JebError, "schema"):
                validate_schema("narrative-review-decisions", bad)
