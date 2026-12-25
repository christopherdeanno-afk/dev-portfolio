"""Command-line interface for the bounded implementation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .errors import AISError
from .evolution import EvolutionFixture, run_evolution_campaign
from .compositional_evolution import CompositeFixture, ProbeCase, run_compositional_campaign
from .pipeline import SynthesisPipeline
from .external_pipeline import ExternalProjectSynthesisPipeline
from .util import write_json
from .behavioral_discovery import BehavioralBudget, BehavioralDiscoveryProvider, BehavioralPreviewPipeline, BehavioralPromotionPipeline


def _json_object(value: str) -> dict[str, object]:
    candidate = Path(value)
    try:
        data = json.loads(candidate.read_text(encoding="utf-8")) if candidate.is_file() else json.loads(value)
    except (OSError, json.JSONDecodeError) as exc:
        raise argparse.ArgumentTypeError(f"Expected a JSON object or path to a JSON object: {exc}") from exc
    if not isinstance(data, dict):
        raise argparse.ArgumentTypeError("Verification values must be a JSON object")
    return data


def _json_array(value: str) -> list[dict[str, object]]:
    candidate = Path(value)
    try:
        data = json.loads(candidate.read_text(encoding="utf-8")) if candidate.is_file() else json.loads(value)
    except (OSError, json.JSONDecodeError) as exc:
        raise argparse.ArgumentTypeError(f"Expected a JSON array or path to a JSON array: {exc}") from exc
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        raise argparse.ArgumentTypeError("Verification cases must be a JSON array of objects")
    return data


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ais", description="Adaptive Interface Synthesis PASS 12 static and restricted behavioral pipelines with operationally validated GUI runtime")
    subcommands = parser.add_subparsers(dest="command", required=True)
    synthesize = subcommands.add_parser("synthesize", help="Generate a wrapper from one supported Python argparse source file")
    synthesize.add_argument("source", type=Path)
    synthesize.add_argument("--project-root", type=Path, default=Path.cwd())
    synthesize.add_argument("--output", type=Path, required=True)
    synthesize.add_argument(
        "--probe-help",
        action="store_true",
        help="Explicitly authorize running the trusted source with --help in a temporary working directory. This is not a sandbox.",
    )

    project = subcommands.add_parser(
        "synthesize-project",
        help="Generate a reusable GUI wrapper from one supported trusted Python project directory or ZIP.",
    )
    project.add_argument("source", type=Path)
    project.add_argument("--project-root", type=Path, default=Path.cwd())
    project.add_argument("--output", type=Path, required=True)
    project.add_argument(
        "--entry-point",
        help="Select one console entry point by name when the source distribution exposes multiple commands.",
    )
    project.add_argument(
        "--probe-help",
        action="store_true",
        help="Authorize root and operation --help execution for the trusted target in temporary directories. This is not a sandbox.",
    )
    project.add_argument(
        "--verification-cases",
        type=_json_array,
        help="Authorize retained adapter executions described by a JSON array of operation/value/workspace expectations.",
    )
    project.add_argument(
        "--auto-probe",
        action="store_true",
        help="Authorize capability-derived bounded executions against the trusted target. This is not a sandbox.",
    )
    project.add_argument(
        "--experimental-behavioral-challenger",
        action="store_true",
        help="Run the disabled-by-default black-box challenger alongside static discovery. It cannot promote support or alter the target.",
    )
    project.add_argument(
        "--require-autonomous-success",
        action="store_true",
        help="Fail the build unless every synthesized minimum target invocation succeeds; requires --auto-probe.",
    )
    synthesize.add_argument(
        "--verification-values",
        type=_json_object,
        help="Explicitly authorize generated-adapter execution using this JSON object. The target must be trusted.",
    )
    synthesize.add_argument("--expected-stdout", help="Require this text in the verification execution stdout")
    synthesize.add_argument(
        "--mutation-campaign",
        action="store_true",
        help="Explicitly authorize a bounded multi-operator mutation campaign with evidence-ranked repair and fresh re-execution against the trusted target.",
    )


    behavioral = subcommands.add_parser(
        "behavioral-discover",
        help="Run the disabled-by-default bounded black-box challenger and write an evidence report; no support is promoted.",
    )
    behavioral.add_argument("source", type=Path)
    behavioral.add_argument("--entry-point")
    behavioral.add_argument("--output", type=Path, required=True)
    behavioral.add_argument("--max-probes", type=int, default=50)
    behavioral.add_argument("--max-depth", type=int, default=3)
    behavioral.add_argument("--timeout", type=float, default=8.0)
    behavioral.add_argument("--no-safe-examples", action="store_true")

    preview = subcommands.add_parser(
        "behavioral-preview",
        help="Build an explicitly experimental non-promoted wrapper preview from behavioral evidence.",
    )
    preview.add_argument("source", type=Path)
    preview.add_argument("--project-root", type=Path, default=Path.cwd())
    preview.add_argument("--entry-point")
    preview.add_argument("--output", type=Path, required=True)
    preview.add_argument("--max-probes", type=int, default=50)
    preview.add_argument("--max-depth", type=int, default=3)
    preview.add_argument("--timeout", type=float, default=8.0)
    preview.add_argument("--verification-cases", type=_json_array)

    promoted = subcommands.add_parser(
        "behavioral-build-accepted",
        help="Build a restricted behavioral-support wrapper from retained discovery and an independently ACCEPTED promotion decision.",
    )
    promoted.add_argument("source", type=Path)
    promoted.add_argument("--project-root", type=Path, default=Path.cwd())
    promoted.add_argument("--entry-point")
    promoted.add_argument("--output", type=Path, required=True)
    promoted.add_argument("--discovery-report", type=Path, required=True)
    promoted.add_argument("--promotion-decision", type=Path, required=True)
    promoted.add_argument("--verification-cases", type=_json_array)

    evolve = subcommands.add_parser(
        "evolve",
        help="Run the bounded PASS 05 structured-rule evolution engine over a trusted generated-wrapper corpus manifest.",
    )
    evolve.add_argument("--corpus", type=Path, required=True, help="JSON manifest containing training and holdout wrapper fixtures")
    evolve.add_argument("--registry", type=Path, required=True, help="Transactional active-rule registry path")
    evolve.add_argument("--report", type=Path, required=True, help="Destination for the internal campaign report")

    composite = subcommands.add_parser(
        "evolve-composite",
        help="Run the PASS 05 compositional rule engine with exact, invalid, and metamorphic probes.",
    )
    composite.add_argument("--corpus", type=Path, required=True, help="JSON manifest containing training and holdout fixtures with probes")
    composite.add_argument("--registry", type=Path, required=True, help="Transactional active rule-bundle registry path")
    composite.add_argument("--report", type=Path, required=True, help="Destination for the internal compositional campaign report")
    return parser


def _load_evolution_manifest(path: Path) -> list[EvolutionFixture]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AISError(f"Unable to read evolution corpus manifest: {exc}") from exc
    entries = payload.get("fixtures") if isinstance(payload, dict) else None
    if not isinstance(entries, list):
        raise AISError("Evolution corpus manifest must contain a fixtures array")
    fixtures: list[EvolutionFixture] = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise AISError(f"Evolution fixture {index} must be an object")
        package_root = Path(str(entry.get("package_root", "")))
        if not package_root.is_absolute():
            package_root = (path.parent / package_root).resolve()
        values = entry.get("values")
        if not isinstance(values, dict):
            raise AISError(f"Evolution fixture {index} values must be an object")
        fixtures.append(
            EvolutionFixture(
                fixture_id=str(entry.get("fixture_id", "")),
                package_root=package_root,
                values=values,
                expected_stdout=str(entry.get("expected_stdout", "")),
                split=str(entry.get("split", "")),
            )
        )
    return fixtures


def _load_composite_manifest(path: Path) -> list[CompositeFixture]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AISError(f"Unable to read compositional corpus manifest: {exc}") from exc
    entries = payload.get("fixtures") if isinstance(payload, dict) else None
    if not isinstance(entries, list):
        raise AISError("Compositional corpus manifest must contain a fixtures array")
    fixtures: list[CompositeFixture] = []
    for fixture_index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise AISError(f"Compositional fixture {fixture_index} must be an object")
        package_root = Path(str(entry.get("package_root", "")))
        if not package_root.is_absolute():
            package_root = (path.parent / package_root).resolve()
        raw_probes = entry.get("probes")
        if not isinstance(raw_probes, list) or not raw_probes:
            raise AISError(f"Compositional fixture {fixture_index} probes must be a nonempty array")
        probes: list[ProbeCase] = []
        for probe_index, probe in enumerate(raw_probes):
            if not isinstance(probe, dict):
                raise AISError(f"Compositional fixture {fixture_index} probe {probe_index} must be an object")
            values = probe.get("values")
            if not isinstance(values, dict):
                raise AISError(f"Compositional fixture {fixture_index} probe {probe_index} values must be an object")
            transformed = probe.get("transformed_values")
            if transformed is not None and not isinstance(transformed, dict):
                raise AISError(f"Compositional fixture {fixture_index} probe {probe_index} transformed_values must be an object")
            tokens = probe.get("expected_error_tokens", [])
            if not isinstance(tokens, list) or not all(isinstance(token, str) for token in tokens):
                raise AISError(f"Compositional fixture {fixture_index} probe {probe_index} expected_error_tokens must be strings")
            probes.append(ProbeCase(
                probe_id=str(probe.get("probe_id", "")),
                kind=str(probe.get("kind", "")),
                values=values,
                expected_stdout=probe.get("expected_stdout"),
                transformed_values=transformed,
                relation=probe.get("relation"),
                relation_parameter=probe.get("relation_parameter"),
                expected_error_tokens=tuple(tokens),
            ))
        fixtures.append(CompositeFixture(
            fixture_id=str(entry.get("fixture_id", "")),
            package_root=package_root,
            split=str(entry.get("split", "")),
            probes=tuple(probes),
        ))
    return fixtures


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "behavioral-discover":
        try:
            budget = BehavioralBudget(max_probes=args.max_probes, max_depth=args.max_depth, timeout_seconds=args.timeout, allow_safe_examples=not args.no_safe_examples)
            report = BehavioralDiscoveryProvider(budget).discover(args.source, entry_point=args.entry_point)
            write_json(args.output.resolve(), report)
        except AISError as exc:
            print(json.dumps({"status": "FAIL", "error_code": exc.code, "error": str(exc), "details": exc.details}, indent=2), file=sys.stderr)
            return 2
        except Exception as exc:
            print(json.dumps({"status": "FAIL", "error_code": "UNEXPECTED_ERROR", "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
            return 1
        print(json.dumps({"status": report.get("status"), "provider_status": report.get("provider_status"), "probe_count": report.get("probe_count"), "operation_count": len(report.get("operations", [])), "report": str(args.output.resolve()), "promotion": "NOT_PROMOTED"}, indent=2, sort_keys=True))
        return 0
    if args.command == "behavioral-preview":
        try:
            budget = BehavioralBudget(max_probes=args.max_probes, max_depth=args.max_depth, timeout_seconds=args.timeout, allow_safe_examples=True)
            result = BehavioralPreviewPipeline(args.project_root.resolve(), budget).run(args.source, args.output, entry_point=args.entry_point, verification_cases=args.verification_cases)
        except AISError as exc:
            print(json.dumps({"status": "FAIL", "error_code": exc.code, "error": str(exc), "details": exc.details}, indent=2), file=sys.stderr)
            return 2
        except Exception as exc:
            print(json.dumps({"status": "FAIL", "error_code": "UNEXPECTED_ERROR", "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
            return 1
        print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
        return 0
    if args.command == "behavioral-build-accepted":
        try:
            discovery = json.loads(args.discovery_report.read_text(encoding="utf-8"))
            promotion = json.loads(args.promotion_decision.read_text(encoding="utf-8"))
            result = BehavioralPromotionPipeline(args.project_root.resolve()).run(
                args.source, args.output, discovery_report=discovery, promotion=promotion,
                entry_point=args.entry_point, verification_cases=args.verification_cases,
            )
        except AISError as exc:
            print(json.dumps({"status": "FAIL", "error_code": exc.code, "error": str(exc), "details": exc.details}, indent=2), file=sys.stderr)
            return 2
        except Exception as exc:
            print(json.dumps({"status": "FAIL", "error_code": "UNEXPECTED_ERROR", "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
            return 1
        print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
        return 0

    if args.command == "synthesize-project":
        if args.require_autonomous_success and not args.auto_probe:
            print("--require-autonomous-success requires --auto-probe", file=sys.stderr)
            return 2
        try:
            result = ExternalProjectSynthesisPipeline(args.project_root.resolve()).run(
                args.source,
                args.output,
                allow_help_probe=args.probe_help,
                allow_autonomous_probe=args.auto_probe,
                require_autonomous_target_success=args.require_autonomous_success,
                verification_cases=args.verification_cases,
                entry_point=args.entry_point,
                allow_behavioral_challenger=args.experimental_behavioral_challenger,
            )
        except AISError as exc:
            print(json.dumps({"status": "FAIL", "error_code": exc.code, "error": str(exc), "details": exc.details}, indent=2), file=sys.stderr)
            return 2
        except Exception as exc:
            print(json.dumps({"status": "FAIL", "error_code": "UNEXPECTED_ERROR", "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
            return 1
        print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
        return 0
    if args.command in {"evolve", "evolve-composite"}:
        try:
            if args.command == "evolve":
                report = run_evolution_campaign(
                    _load_evolution_manifest(args.corpus.resolve()),
                    registry_path=args.registry.resolve(),
                )
            else:
                report = run_compositional_campaign(
                    _load_composite_manifest(args.corpus.resolve()),
                    registry_path=args.registry.resolve(),
                    max_target_executions=2000,
                )
            write_json(args.report.resolve(), report)
        except AISError as exc:
            print(json.dumps({"status": "FAIL", "error_code": exc.code, "error": str(exc), "details": exc.details}, indent=2), file=sys.stderr)
            return 2
        except Exception as exc:
            print(json.dumps({"status": "FAIL", "error_code": "UNEXPECTED_ERROR", "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
            return 1
        print(json.dumps({"status": report["status"], "campaign_id": report["campaign_id"], "campaign_digest": report["campaign_digest"], "report": str(args.report.resolve())}, indent=2, sort_keys=True))
        return 0

    if args.command != "synthesize":
        raise AssertionError(args.command)
    if args.expected_stdout is not None and args.verification_values is None:
        print("--expected-stdout requires --verification-values", file=sys.stderr)
        return 2
    if args.mutation_campaign and args.verification_values is None:
        print("--mutation-campaign requires --verification-values", file=sys.stderr)
        return 2
    try:
        result = SynthesisPipeline(args.project_root).run(
            args.source,
            args.output,
            allow_help_probe=args.probe_help,
            verification_values=args.verification_values,
            expected_stdout=args.expected_stdout,
            run_mutation_campaign=args.mutation_campaign,
        )
    except AISError as exc:
        print(json.dumps({"status": "FAIL", "error_code": exc.code, "error": str(exc), "details": exc.details}, indent=2), file=sys.stderr)
        return 2
    except Exception as exc:
        print(json.dumps({"status": "FAIL", "error_code": "UNEXPECTED_ERROR", "error": f"{type(exc).__name__}: {exc}"}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(result.to_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
