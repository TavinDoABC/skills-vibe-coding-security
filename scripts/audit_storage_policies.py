#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class PolicyFinding:
    file: Path
    line: int
    name: str
    severity: str
    reason: str
    snippet: str


POLICY_RE = re.compile(
    r'create\s+policy\s+"(?P<name>[^"]+)".*?on\s+storage\.objects(?P<body>.*?);',
    re.IGNORECASE | re.DOTALL,
)

ACTION_RE = re.compile(r"\bfor\s+(select|insert|update|delete)\b", re.IGNORECASE)
ROLE_RE = re.compile(r'\bto\s+"?(?P<role>[a-zA-Z0-9_]+)"?', re.IGNORECASE)

PATH_SCOPE_HINTS = (
    "storage.foldername",
    "split_part",
    "name like",
    "position(",
    "regexp_split_to_array",
    "owner",
    "restaurant_id",
    "user_id",
    "can_manage_",
    "is_platform_admin",
    "request_role(",
)


def iter_sql_files(root: Path, include_migrations: bool, include_archive: bool):
    seen: set[Path] = set()
    schema_dump = root / "schema_dump.sql"
    if schema_dump.exists():
        seen.add(schema_dump)
        yield schema_dump

    if not include_migrations:
        return

    migrations_dir = root / "supabase" / "migrations"
    if not migrations_dir.exists():
        return

    for path in migrations_dir.rglob("*.sql"):
        if not include_archive and "archive" in path.parts:
            continue
        if path not in seen:
            seen.add(path)
            yield path


def line_number_for_offset(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def extract_action(body: str) -> str:
    match = ACTION_RE.search(body)
    return match.group(1).upper() if match else "UNKNOWN"


def extract_role(body: str) -> str:
    match = ROLE_RE.search(body)
    return (match.group("role") if match else "").lower()


def has_path_scope(body: str) -> bool:
    lowered = body.lower()
    return any(hint in lowered for hint in PATH_SCOPE_HINTS)


def inspect_policy(file_path: Path, text: str) -> list[PolicyFinding]:
    findings: list[PolicyFinding] = []
    for match in POLICY_RE.finditer(text):
        name = match.group("name")
        body = match.group("body")
        start_line = line_number_for_offset(text, match.start())
        body_flat = " ".join(body.split())
        action = extract_action(body)
        role = extract_role(body)
        lowered = body.lower()

        if role == "service_role":
            continue

        rules: list[tuple[str, str]] = []
        if re.search(r"using\s*\(\s*true\s*\)|with\s+check\s*\(\s*true\s*\)", body, re.IGNORECASE):
            if action == "SELECT":
                rules.append(("medium", "policy allows unconditional public read; confirm this is intentional"))
            else:
                rules.append(("high", "policy allows unconditional mutation access"))

        if "auth.uid() is not null" in lowered and action in {"INSERT", "UPDATE", "DELETE"} and not has_path_scope(body):
            rules.append(("medium", "policy trusts any authenticated user without visible ownership or path scoping"))

        if re.search(r"bucket_id\s*=\s*'[^']+'", body, re.IGNORECASE) and not has_path_scope(body):
            if action == "SELECT":
                rules.append(("low", "policy is bucket-scoped public read; review if bucket should really be public"))
            elif role in {"authenticated", ""}:
                rules.append(("high", "policy is bucket-scoped write path without visible path ownership"))

        for severity, reason in rules:
            findings.append(
                PolicyFinding(
                    file=file_path,
                    line=start_line,
                    name=name,
                    severity=severity,
                    reason=reason,
                    snippet=body_flat[:240],
                )
            )
    return findings


def render_markdown(findings: list[PolicyFinding], root: Path, include_migrations: bool) -> str:
    lines: list[str] = [
        "# Supabase Storage Policy Audit",
        "",
        f"Root: `{root}`",
        f"- Mode: `{'current+history' if include_migrations else 'current-state-first'}`",
        "",
    ]
    if not findings:
        lines.append("No suspicious storage policy patterns detected.")
        return "\n".join(lines)

    lines.append("| Severity | Policy | Location | Reason |")
    lines.append("| --- | --- | --- | --- |")
    for item in findings:
        rel = item.file.relative_to(root)
        lines.append(
            f"| {item.severity} | {item.name} | `{rel}:{item.line}` | {item.reason} |"
        )
    lines.append("")
    lines.append("## Snippets")
    lines.append("")
    for item in findings:
        rel = item.file.relative_to(root)
        lines.append(f"- `{rel}:{item.line}` `{item.snippet}`")
    lines.append("")
    lines.append("## Notes")
    lines.append("")
    lines.append("- Current-state-first mode prefers `schema_dump.sql` and skips migration history unless requested.")
    lines.append("- Bucket-level public read is not automatically a bug; write/update/delete is riskier.")
    lines.append("- Complex helper functions may still require manual review even when false positives are reduced.")
    return "\n".join(lines)


def render_json(findings: list[PolicyFinding], root: Path, include_migrations: bool) -> str:
    payload = {
        "root": str(root),
        "mode": "current+history" if include_migrations else "current-state-first",
        "findings": [
            {
                **asdict(item),
                "file": str(item.file.relative_to(root)),
            }
            for item in findings
        ],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Supabase storage policies for broad write/read scope.")
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("--output", "-o", help="Write report to file")
    parser.add_argument("--format", choices=("md", "json"), default="md")
    parser.add_argument("--include-migrations", action="store_true", help="Also scan migrations history")
    parser.add_argument("--include-archive", action="store_true", help="Include archive migration folder when scanning history")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    findings: list[PolicyFinding] = []
    for file_path in iter_sql_files(root, args.include_migrations, args.include_archive):
        try:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        findings.extend(inspect_policy(file_path, text))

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
