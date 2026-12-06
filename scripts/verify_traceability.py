#!/usr/bin/env python3
"""Verify requirement traceability across design and test documents.

Checks coverage and referential integrity across:
  - 02-system-requirements.md (SYS-REQ-NNN)
  - 03-software-design.md     (MOD-NNN -> SYS-REQ-NNN)
  - 04-software-requirements.md (SW-REQ-NNN -> MOD-NNN, SYS-REQ-NNN)
  - 05-test-requirements.md   (TC-REQ-NNN -> SW-REQ-NNN)
  - 06-test-execution-report.md (TC-REQ-NNN -> PASS)
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ID_PATTERNS = {
    "US": re.compile(r"\bUS-\d+\b"),
    "SYS_REQ": re.compile(r"\bSYS-REQ-\d+\b"),
    "MOD": re.compile(r"\bMOD-\d+\b"),
    "SW_REQ": re.compile(r"\bSW-REQ-\d+\b"),
    "TC_REQ": re.compile(r"\bTC-REQ-\d+\b"),
}


def parse_markdown_table_rows(text: str) -> list[list[str]]:
    """Extract data rows (excluding headers and separator lines) from Markdown tables."""
    rows: list[list[str]] = []
    in_code_block = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block or not line.startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in line.strip("|").split("|")]
        if not cells or all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells):
            continue
        rows.append(cells)
    return rows


def extract_ids(text: str, kind: str) -> list[str]:
    """Return unique IDs of the requested kind preserving appearance order."""
    seen: set[str] = set()
    ordered: list[str] = []
    for match in ID_PATTERNS[kind].findall(text):
        if match not in seen:
            seen.add(match)
            ordered.append(match)
    return ordered


def parse_system_requirements(path: Path) -> tuple[set[str], list[str]]:
    """Parse SYS-REQ definitions from 02-system-requirements.md."""
    errors: list[str] = []
    sys_reqs: set[str] = set()
    for cells in parse_markdown_table_rows(path.read_text(encoding="utf-8")):
        first = cells[0]
        if re.fullmatch(r"SYS-REQ-\d+", first):
            if first in sys_reqs:
                errors.append(f"[{path.name}] Duplicate definition: {first}")
            sys_reqs.add(first)
    if not sys_reqs:
        errors.append(f"[{path.name}] No SYS-REQ-NNN rows found in Markdown tables.")
    return sys_reqs, errors


def parse_software_design(
    path: Path, valid_sys_reqs: set[str]
) -> tuple[dict[str, set[str]], list[str]]:
    """Parse MOD -> SYS-REQ mappings from 03-software-design.md."""
    errors: list[str] = []
    mod_to_sys: dict[str, set[str]] = {}
    for cells in parse_markdown_table_rows(path.read_text(encoding="utf-8")):
        first = cells[0]
        if re.fullmatch(r"MOD-\d+", first):
            row_text = " | ".join(cells[1:])
            mapped = set(extract_ids(row_text, "SYS_REQ"))
            unknown = sorted(mapped - valid_sys_reqs)
            if unknown:
                errors.append(
                    f"[{path.name}] {first} references undefined SYS-REQ(s): {', '.join(unknown)}"
                )
            mod_to_sys.setdefault(first, set()).update(mapped)

    if not mod_to_sys:
        errors.append(
            f"[{path.name}] No MOD-NNN mapping rows found in Markdown tables."
        )
        return mod_to_sys, errors

    for mod_id, mapped in sorted(mod_to_sys.items()):
        if not mapped:
            errors.append(
                f"[{path.name}] {mod_id} has no mapped SYS-REQ-NNN in any table row."
            )

    covered_sys = set().union(*mod_to_sys.values())
    uncovered = sorted(valid_sys_reqs - covered_sys)
    if uncovered:
        errors.append(
            f"[{path.name}] Uncovered SYS-REQ(s) not mapped to any MOD: {', '.join(uncovered)}"
        )
    return mod_to_sys, errors


def parse_software_requirements(
    path: Path, valid_mods: set[str], valid_sys_reqs: set[str]
) -> tuple[dict[str, tuple[set[str], set[str]]], list[str]]:
    """Parse SW-REQ -> (MOD, SYS-REQ) mappings from 04-software-requirements.md."""
    errors: list[str] = []
    sw_map: dict[str, tuple[set[str], set[str]]] = {}
    for cells in parse_markdown_table_rows(path.read_text(encoding="utf-8")):
        first = cells[0]
        if re.fullmatch(r"SW-REQ-\d+", first):
            if first in sw_map:
                errors.append(f"[{path.name}] Duplicate definition: {first}")
            row_text = " | ".join(cells[1:])
            mods = set(extract_ids(row_text, "MOD"))
            sys_reqs = set(extract_ids(row_text, "SYS_REQ"))
            if not mods:
                errors.append(f"[{path.name}] {first} does not reference any MOD-NNN.")
            if not sys_reqs:
                errors.append(f"[{path.name}] {first} does not reference any SYS-REQ-NNN.")
            unknown_mods = sorted(mods - valid_mods)
            if unknown_mods:
                errors.append(
                    f"[{path.name}] {first} references undefined MOD(s): {', '.join(unknown_mods)}"
                )
            unknown_sys = sorted(sys_reqs - valid_sys_reqs)
            if unknown_sys:
                errors.append(
                    f"[{path.name}] {first} references undefined SYS-REQ(s): {', '.join(unknown_sys)}"
                )
            sw_map[first] = (mods, sys_reqs)

    if not sw_map:
        errors.append(f"[{path.name}] No SW-REQ-NNN rows found in Markdown tables.")
        return sw_map, errors

    covered_mods = set().union(*(m for m, _ in sw_map.values()))
    covered_sys = set().union(*(s for _, s in sw_map.values()))
    uncovered_mods = sorted(valid_mods - covered_mods)
    uncovered_sys = sorted(valid_sys_reqs - covered_sys)
    if uncovered_mods:
        errors.append(
            f"[{path.name}] MOD(s) with no exported SW-REQ: {', '.join(uncovered_mods)}"
        )
    if uncovered_sys:
        errors.append(
            f"[{path.name}] SYS-REQ(s) not refined into any SW-REQ: {', '.join(uncovered_sys)}"
        )
    return sw_map, errors


def parse_test_requirements(
    path: Path,
    valid_sw_reqs: set[str],
    valid_mods: set[str],
    valid_sys_reqs: set[str],
) -> tuple[dict[str, set[str]], list[str]]:
    """Parse TC-REQ -> SW-REQ mappings from 05-test-requirements.md."""
    errors: list[str] = []
    tc_map: dict[str, set[str]] = {}
    for cells in parse_markdown_table_rows(path.read_text(encoding="utf-8")):
        first = cells[0]
        if re.fullmatch(r"TC-REQ-\d+", first):
            if first in tc_map:
                errors.append(f"[{path.name}] Duplicate definition: {first}")
            row_text = " | ".join(cells[1:])
            sw_reqs = set(extract_ids(row_text, "SW_REQ"))
            mods = set(extract_ids(row_text, "MOD"))
            sys_reqs = set(extract_ids(row_text, "SYS_REQ"))
            if not sw_reqs:
                errors.append(f"[{path.name}] {first} does not reference any SW-REQ-NNN.")
            unknown_sw = sorted(sw_reqs - valid_sw_reqs)
            if unknown_sw:
                errors.append(
                    f"[{path.name}] {first} references undefined SW-REQ(s): {', '.join(unknown_sw)}"
                )
            unknown_mods = sorted(mods - valid_mods)
            if unknown_mods:
                errors.append(
                    f"[{path.name}] {first} references undefined MOD(s): {', '.join(unknown_mods)}"
                )
            unknown_sys = sorted(sys_reqs - valid_sys_reqs)
            if unknown_sys:
                errors.append(
                    f"[{path.name}] {first} references undefined SYS-REQ(s): {', '.join(unknown_sys)}"
                )
            tc_map[first] = sw_reqs

    if not tc_map:
        errors.append(f"[{path.name}] No TC-REQ-NNN rows found in Markdown tables.")
        return tc_map, errors

    covered_sw = set().union(*tc_map.values())
    uncovered_sw = sorted(valid_sw_reqs - covered_sw)
    if uncovered_sw:
        errors.append(
            f"[{path.name}] SW-REQ(s) with NO corresponding TC-REQ: {', '.join(uncovered_sw)}"
        )
    return tc_map, errors


def parse_test_execution_report(
    path: Path, valid_tc_reqs: set[str]
) -> tuple[dict[str, str], list[str]]:
    """Parse TC-REQ execution results from 06-test-execution-report.md."""
    errors: list[str] = []
    tc_status: dict[str, str] = {}
    for cells in parse_markdown_table_rows(path.read_text(encoding="utf-8")):
        first = cells[0]
        if re.fullmatch(r"TC-REQ-\d+", first):
            if first not in valid_tc_reqs:
                errors.append(
                    f"[{path.name}] Report references undefined TC-REQ: {first}"
                )
            norm_cells = [c.strip("*_ `").upper() for c in cells[1:]]
            if any(c in ("PASS", "PASSED") for c in norm_cells):
                status = "PASS"
            elif any(c in ("FAIL", "FAILED") for c in norm_cells):
                status = "FAIL"
            elif any(c in ("SKIP", "SKIPPED", "PENDING", "BLOCKED") for c in norm_cells):
                status = "NOT_PASSED"
            else:
                status = "UNKNOWN"
            if first in tc_status and tc_status[first] != status:
                errors.append(
                    f"[{path.name}] Conflicting execution statuses for {first}"
                )
            tc_status[first] = status

    if not tc_status:
        errors.append(
            f"[{path.name}] No TC-REQ-NNN execution rows found in Markdown tables."
        )
        return tc_status, errors

    missing_tcs = sorted(valid_tc_reqs - set(tc_status.keys()))
    if missing_tcs:
        errors.append(
            f"[{path.name}] TC-REQ(s) not executed in report: {', '.join(missing_tcs)}"
        )

    non_passing = sorted(tc for tc, st in tc_status.items() if st != "PASS")
    if non_passing:
        errors.append(
            f"[{path.name}] TC-REQ(s) without PASS status: "
            + ", ".join(f"{tc}({tc_status[tc]})" for tc in non_passing)
        )
    return tc_status, errors


def detect_stage(docs_dir: Path) -> int:
    """Detect highest present stage based on standard filenames."""
    if (docs_dir / "06-test-execution-report.md").exists():
        return 7
    if (docs_dir / "05-test-requirements.md").exists():
        return 6
    if (docs_dir / "04-software-requirements.md").exists():
        return 5
    if (docs_dir / "03-software-design.md").exists():
        return 4
    return 3


def verify(docs_dir: Path, stage: int) -> int:
    """Run traceability checks up to the specified stage (4, 5, 6, or 7)."""
    sys_req_file = docs_dir / "02-system-requirements.md"
    sw_design_file = docs_dir / "03-software-design.md"
    sw_req_file = docs_dir / "04-software-requirements.md"
    tc_req_file = docs_dir / "05-test-requirements.md"
    exec_report_file = docs_dir / "06-test-execution-report.md"

    required_files = [sys_req_file]
    if stage >= 4:
        required_files.append(sw_design_file)
    if stage >= 5:
        required_files.append(sw_req_file)
    if stage >= 6:
        required_files.append(tc_req_file)
    if stage >= 7:
        required_files.append(exec_report_file)

    missing = [f.name for f in required_files if not f.exists()]
    if missing:
        print(f"ERROR: Missing required document(s) in {docs_dir}: {', '.join(missing)}")
        return 1

    all_errors: list[str] = []
    sys_reqs, errs = parse_system_requirements(sys_req_file)
    all_errors.extend(errs)
    print(f"SYS-REQ count: {len(sys_reqs)}")

    mod_to_sys: dict[str, set[str]] = {}
    if stage >= 4:
        mod_to_sys, errs = parse_software_design(sw_design_file, sys_reqs)
        all_errors.extend(errs)
        print(f"MOD count:     {len(mod_to_sys)}")

    sw_map: dict[str, tuple[set[str], set[str]]] = {}
    if stage >= 5:
        sw_map, errs = parse_software_requirements(
            sw_req_file, set(mod_to_sys.keys()), sys_reqs
        )
        all_errors.extend(errs)
        print(f"SW-REQ count:  {len(sw_map)}")

    tc_map: dict[str, set[str]] = {}
    if stage >= 6:
        tc_map, errs = parse_test_requirements(
            tc_req_file, set(sw_map.keys()), set(mod_to_sys.keys()), sys_reqs
        )
        all_errors.extend(errs)
        print(f"TC-REQ count:  {len(tc_map)}")

    if stage >= 7:
        tc_status, errs = parse_test_execution_report(
            exec_report_file, set(tc_map.keys())
        )
        all_errors.extend(errs)
        passed = sum(1 for st in tc_status.values() if st == "PASS")
        print(f"TC executed:   {len(tc_status)} (PASS: {passed})")

    if all_errors:
        print("\nTraceability check FAILED:")
        for err in all_errors:
            print(f"  - {err}")
        return 1

    print(f"\nTraceability check PASSED (stage {stage}). 100% coverage verified.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify bidirectional requirement traceability in project docs."
    )
    parser.add_argument(
        "docs_dir",
        type=Path,
        help="Path to the project design docs directory (e.g., ./docs)",
    )
    parser.add_argument(
        "--stage",
        choices=["auto", "3", "4", "5", "6", "7"],
        default="auto",
        help="Highest lifecycle stage to verify (default: auto-detect).",
    )
    args = parser.parse_args()
    if not args.docs_dir.is_dir():
        print(f"ERROR: Directory not found: {args.docs_dir}")
        return 1
    stage = detect_stage(args.docs_dir) if args.stage == "auto" else int(args.stage)
    return verify(args.docs_dir, stage)


if __name__ == "__main__":
    sys.exit(main())
