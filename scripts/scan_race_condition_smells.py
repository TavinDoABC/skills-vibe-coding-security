#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass
class Finding:
    category: str
    file: Path
    line: int
    severity: str
    title: str
    note: str
    snippet: str


FUNCTION_BLOCK_RE = re.compile(
    r"create\s+(or\s+replace\s+)?function\s+(?P<name>[a-zA-Z0-9_\.\"']+)\s*\(.*?\)\s+returns.*?(?:as\s+\$\$)(?P<body>.*?)(?:\$\$)",
    re.IGNORECASE | re.DOTALL,
)

MAX_PLUS_ONE_RE = re.compile(r"coalesce\s*\(\s*max\s*\(.*?\)\s*,\s*0\s*\)\s*\+\s*1|max\s*\(.*?\)\s*\+\s*1", re.IGNORECASE)
SQL_READ_RE = re.compile(r"\bselect\b", re.IGNORECASE)
SQL_WRITE_RE = re.compile(r"\b(update|insert|delete|upsert)\b", re.IGNORECASE)
SQL_GUARD_RE = re.compile(r"for update|skip locked|on conflict|advisory|serializable", re.IGNORECASE)

CODE_READ_RE = re.compile(r"\.select\s*\(|\.single\s*\(|\.maybeSingle\s*\(|\bselect\b", re.IGNORECASE)
CODE_WRITE_RE = re.compile(r"\.(update|insert|upsert|delete)\s*\(|\b(update|insert|delete|upsert)\b", re.IGNORECASE)
CODE_TX_RE = re.compile(r"transaction|serializable|for update|on conflict|skip locked|advisory|begin\s*\(|commit\s*\(|rollback\s*\(", re.IGNORECASE)
PROMISE_ALL_RE = re.compile(r"Promise\.all(?:Settled)?\s*\(", re.IGNORECASE)
STATUS_UPDATE_RE = re.compile(r"status\s*[:=]", re.IGNORECASE)

BUSINESS_KEYWORDS = (
    "balance",
    "cart",
    "checkout",
    "commission",
    "counter",
    "credit",
    "favorite",
    "inventory",
    "like",
    "loyalty",
    "order",
    "payment",
    "payout",
    "pix",
    "redeem",
    "redemption",
    "refund",
    "reward",
    "session",
    "stock",
    "wallet",
)

BACKEND_SUFFIXES = {".ts", ".tsx", ".js", ".jsx", ".py", ".rb"}


def relevant_files(root: Path, include_migrations: bool, include_archive: bool) -> Iterable[Path]:
    seen: set[Path] = set()

    schema_dump = root / "schema_dump.sql"
    if schema_dump.exists():
        seen.add(schema_dump)
        yield schema_dump

    for folder in ("supabase/functions", "supabase/migrations"):
        base = root / folder
        if not base.exists():
            continue
        if folder.endswith("migrations") and not include_migrations:
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if not include_archive and "archive" in path.parts:
                continue
            if path.suffix.lower() not in BACKEND_SUFFIXES and path.name != "schema_dump.sql" and path.suffix.lower() != ".sql":
                continue
            if path not in seen:
                seen.add(path)
                yield path


def line_number_for_offset(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def has_business_context(text: str) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in BUSINESS_KEYWORDS)


def make_finding(category: str, file: Path, line: int, severity: str, title: str, note: str, snippet: str) -> Finding:
    return Finding(
        category=category,
        file=file,
        line=line,
        severity=severity,
        title=title,
        note=note,
        snippet=" ".join(snippet.split())[:260],
    )


def scan_sql_file(path: Path, text: str) -> list[Finding]:
    findings: list[Finding] = []

    for match in MAX_PLUS_ONE_RE.finditer(text):
        findings.append(
            make_finding(
                "max-plus-one-counter",
                path,
                line_number_for_offset(text, match.start()),
                "high",
                "MAX()+1 counter allocation",
                "Counter generation based on MAX()+1 is a classic race-condition smell under concurrency.",
                match.group(0),
            )
        )

    for match in FUNCTION_BLOCK_RE.finditer(text):
        name = match.group("name").strip('"')
        body = match.group("body")
        lowered = body.lower()
        if not has_business_context(lowered):
            continue

        has_read = bool(SQL_READ_RE.search(body))
        has_write = bool(SQL_WRITE_RE.search(body))
        has_guard = bool(SQL_GUARD_RE.search(body))
        line = line_number_for_offset(text, match.start())

        if has_read and has_write and not has_guard:
            findings.append(
                make_finding(
                    "sql-read-then-write-review",
                    path,
                    line,
                    "medium",
                    f"SQL function `{name}` reads then mutates without visible lock",
                    "Function mixes SELECT and mutation around business-sensitive data without visible FOR UPDATE, ON CONFLICT, advisory lock, or serializable guard.",
                    body,
                )
            )

        if "status" in lowered and has_write and "where" not in lowered and "if" not in lowered:
            findings.append(
                make_finding(
                    "sql-status-transition-review",
                    path,
                    line,
                    "medium",
                    f"SQL function `{name}` mutates status without obvious transition guard",
                    "Status-like transitions deserve explicit previous-state checks or idempotency guards to avoid replay and duplicate processing.",
                    body,
                )
            )

    return findings


def window(lines: list[str], start_index: int, before: int = 6, after: int = 24) -> str:
    start = max(0, start_index - before)
    end = min(len(lines), start_index + after + 1)
    return "\n".join(lines[start:end])


def scan_backend_file(path: Path, text: str) -> list[Finding]:
    findings: list[Finding] = []
    lines = text.splitlines()

    for idx, line in enumerate(lines):
        current = line.strip()
        current_lower = current.lower()
        around = window(lines, idx)
        around_lower = around.lower()
        line_no = idx + 1

        if PROMISE_ALL_RE.search(current) and has_business_context(around_lower) and CODE_WRITE_RE.search(around):
            findings.append(
                make_finding(
                    "parallel-mutation-review",
                    path,
                    line_no,
                    "medium",
                    "Parallel mutation flow",
                    "Concurrent Promise.all-style writes around business-sensitive data should be reviewed for duplicate processing, ordering issues, and missing idempotency.",
                    around,
                )
            )

        if CODE_READ_RE.search(current):
            forward = window(lines, idx, before=2, after=28)
            forward_lower = forward.lower()
            if has_business_context(forward_lower) and CODE_WRITE_RE.search(forward) and not CODE_TX_RE.search(forward):
                findings.append(
                    make_finding(
                        "backend-read-then-write-review",
                        path,
                        line_no,
                        "medium",
                        "Read-then-write business flow without visible transaction guard",
                        "Backend flow appears to read and then mutate business-sensitive state without visible transaction/locking hints. Review for races like double checkout, refund abuse, or duplicate entitlement.",
                        forward,
                    )
                )

        mutation_nearby = "\n".join(lines[max(0, idx - 2):min(len(lines), idx + 3)])
        mutation_nearby_lower = mutation_nearby.lower()
        if STATUS_UPDATE_RE.search(current) and CODE_WRITE_RE.search(mutation_nearby) and has_business_context(mutation_nearby_lower):
            prev = "\n".join(lines[max(0, idx - 6):idx]).lower()
            if "if " not in prev and "switch" not in prev and "case " not in prev and "existing" not in prev:
                findings.append(
                    make_finding(
                        "backend-status-transition-review",
                        path,
                        line_no,
                        "low",
                        "Status mutation without nearby guard",
                        "Status or payment-state updates near order/payment logic should be reviewed for replay and idempotency protections.",
                        mutation_nearby,
                    )
                )

    return findings


def dedupe_findings(findings: list[Finding]) -> list[Finding]:
    seen: set[tuple[str, str, int, str]] = set()
    unique: list[Finding] = []
    for finding in findings:
        key = (finding.category, str(finding.file), finding.line, finding.title)
        if key in seen:
            continue
        seen.add(key)
        unique.append(finding)
    return unique


def scan_file(path: Path) -> list[Finding]:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []

    if path.suffix.lower() == ".sql" or path.name == "schema_dump.sql":
        return scan_sql_file(path, text)
    return scan_backend_file(path, text)


def render_markdown(findings: list[Finding], root: Path, include_migrations: bool) -> str:
    lines = [
        "# Race Condition Smell Scan",
        "",
        f"Root: `{root}`",
        f"- Mode: `{'current+history' if include_migrations else 'current-state-first'}`",
        "",
    ]

    if not findings:
        lines.append("No obvious race-condition smells detected.")
        return "\n".join(lines)

    grouped: dict[str, list[Finding]] = {}
    for finding in findings:
        grouped.setdefault(finding.category, []).append(finding)

    for category in sorted(grouped):
        lines.append(f"## {category}")
        lines.append("")
        for finding in grouped[category]:
            rel = finding.file.relative_to(root)
            lines.append(f"- `{rel}:{finding.line}` [{finding.severity}] {finding.title}")
            lines.append(f"  - {finding.note}")
        lines.append("")

    lines.append("## Notes")
    lines.append("")
    lines.append("- This scanner looks for concurrency and idempotency smells, not confirmed exploits.")
    lines.append("- Medium findings usually need code review plus replay under concurrent load.")
    lines.append("- High findings typically deserve immediate transactional redesign or unique/locking guards.")
    return "\n".join(lines)


def render_json(findings: list[Finding], root: Path, include_migrations: bool) -> str:
    payload = {
        "root": str(root),
        "mode": "current+history" if include_migrations else "current-state-first",
        "findings": [
            {**asdict(item), "file": str(item.file.relative_to(root))}
            for item in findings
        ],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan SQL and backend code for race-condition and idempotency smells.")
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("--output", "-o", help="Write report to file")
    parser.add_argument("--format", choices=("md", "json"), default="md")
    parser.add_argument("--include-migrations", action="store_true", help="Also scan migrations history")
    parser.add_argument("--include-archive", action="store_true", help="Include archive migrations when history scan is enabled")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    findings: list[Finding] = []
    for file_path in relevant_files(root, args.include_migrations, args.include_archive):
        findings.extend(scan_file(file_path))

    findings = dedupe_findings(findings)
    findings.sort(key=lambda item: (item.category, str(item.file), item.line, item.title))

    report = (
        render_json(findings, root, args.include_migrations)
        if args.format == "json"
        else render_markdown(findings, root, args.include_migrations)
    )

    if args.output:
        output = Path(args.output).resolve()
        output.write_text(report, encoding="utf-8")
        print(output)
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
