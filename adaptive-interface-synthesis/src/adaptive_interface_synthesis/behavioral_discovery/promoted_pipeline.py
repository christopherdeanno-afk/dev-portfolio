"""PASS 11 restricted behavioral-support customer pipeline."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from adaptive_interface_synthesis.contracts import CURRENT_PASS_ID, CURRENT_VERSION
from adaptive_interface_synthesis.models import SynthesisResult
from adaptive_interface_synthesis.project_capability import (
    build_project_capability_model,
    upgrade_model_for_pass07,
    upgrade_model_for_pass08,
    upgrade_model_for_pass09,
    upgrade_model_for_pass10,
    upgrade_model_for_pass12,
)
from adaptive_interface_synthesis.project_intake import ProjectIntakeManager
from adaptive_interface_synthesis.project_packaging import ProjectCustomerPackageBuilder
from adaptive_interface_synthesis.project_validation import validate_project_model
from adaptive_interface_synthesis.project_verification import verify_project_package
from adaptive_interface_synthesis.util import safe_slug, write_json

from .claims import validate_behavioral_claim
from .model_builder import behavioral_help_report, to_project_parser_spec


class BehavioralPromotionPipeline:
    """Build a customer wrapper only from an independently accepted promotion."""

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root.resolve()

    def run(
        self,
        source: Path,
        output_root: Path,
        *,
        discovery_report: dict[str, Any],
        promotion: dict[str, Any],
        entry_point: str | None = None,
        verification_cases: list[dict[str, Any]] | None = None,
    ) -> SynthesisResult:
        if promotion.get("status") != "ACCEPTED":
            raise ValueError("Restricted behavioral wrapper requires ACCEPTED promotion")
        if promotion.get("provider_direct_promotion_authority") is not False:
            raise ValueError("Behavioral provider cannot own direct promotion authority")
        validate_behavioral_claim(promotion.get("claim", {}), require_accepted=True)
        receipt = ProjectIntakeManager(self.project_root).accept(source)
        if receipt.source_tree_sha256 != promotion["claim"]["target_tree_sha256"]:
            raise ValueError("Promotion target hash does not match accepted intake source")
        safe_root = Path(receipt.safe_copy)
        if discovery_report.get("status") != "DISCOVERED":
            raise ValueError("Accepted behavioral wrapper requires DISCOVERED report")
        spec = to_project_parser_spec(discovery_report)
        help_report = behavioral_help_report(discovery_report)
        model06, _gui, facts, rules = build_project_capability_model(receipt, discovery_report["identity"], spec, help_report)
        model10 = upgrade_model_for_pass10(
            upgrade_model_for_pass09(
                upgrade_model_for_pass08(
                    upgrade_model_for_pass07(model06),
                    discovery_report["identity"],
                )
            )
        )
        model = upgrade_model_for_pass12(model10, promotion)
        validate_project_model(model)
        distribution = discovery_report["identity"].get("distribution", {})
        name = f"PASS_11_{distribution.get('name') or receipt.source_name}-{distribution.get('version') or 'unknown'}"
        if entry_point:
            name += f"-{entry_point}"
        builder = ProjectCustomerPackageBuilder(output_root)
        package_root, package_zip = builder.build(
            job_id=receipt.job_id + "-behavioral-promoted",
            source_root=safe_root,
            source_name=name,
            source_tree_sha256=receipt.source_tree_sha256,
            model=model,
            gui_contract=model["gui"],
            facts=facts,
            rules=rules,
            help_report=help_report,
            package_version=CURRENT_VERSION,
            pass_id=CURRENT_PASS_ID,
        )
        write_json(package_root / "verification/BEHAVIORAL_SUPPORT_RECEIPT.json", {
            "schema_version": 1,
            "pass_id": CURRENT_PASS_ID,
            "status": "ACCEPTED",
            "support_source": "RESTRICTED_BEHAVIORAL_SUPPORT",
            "authority_id": promotion["authority_id"],
            "promotion_digest": promotion["promotion_digest"],
            "claim_id": promotion["claim"]["claim_id"],
            "target_tree_sha256": promotion["claim"]["target_tree_sha256"],
            "repeated_discovery_count": promotion["claim"]["repeated_discovery_count"],
            "positive_execution_count": promotion["claim"]["positive_execution_count"],
            "negative_probe_count": promotion["claim"]["negative_probe_count"],
            "holdout_execution_count": promotion["claim"]["holdout_execution_count"],
            "support_boundary": promotion["claim"]["support_boundary"],
            "raw_campaign_evidence_included": False,
            "provider_direct_promotion_authority": False,
        })
        verification = verify_project_package(package_root, verification_cases)
        write_json(package_root / "verification/pass11_behavioral_acceptance.json", {
            "schema_version": 1,
            "pass_id": CURRENT_PASS_ID,
            "status": "PASS",
            "package_verification": verification,
            "support_source": "RESTRICTED_BEHAVIORAL_SUPPORT",
            "promotion_status": "ACCEPTED",
        })
        builder.finalize(package_root, package_zip)
        evidence = self.project_root / "23_EVIDENCE_AND_AUDIT/evidence_store/behavioral_promotions" / f"{safe_slug(name)}.json"
        write_json(evidence, {
            "schema_version": 1,
            "pass_id": CURRENT_PASS_ID,
            "promotion_digest": promotion["promotion_digest"],
            "claim_id": promotion["claim"]["claim_id"],
            "package_zip": str(package_zip),
        })
        return SynthesisResult(
            job_id=receipt.job_id,
            status="RESTRICTED_BEHAVIORAL_WRAPPER_BUILT",
            package_directory=package_root,
            package_zip=package_zip,
            capability_model=package_root / "application/capability_model/capability_model.json",
            evidence_report=evidence,
            verification_status="PASS_RESTRICTED_BEHAVIORAL_SUPPORT",
            mutation_status="ACCEPTED_BY_INDEPENDENT_PROMOTION_GATE",
        )
