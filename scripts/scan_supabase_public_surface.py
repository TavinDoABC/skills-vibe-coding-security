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
    text: str
    severity: str
    note: str


POLICY_RE = re.compile(
    r'CREATE POLICY "(?P<name>[^"]+)" ON "(?P<schema>[^"]+)"\."(?P<table>[^"]+)" FOR (?P<action>[A-Z]+)(?: TO "(?P<role>[^"]+)")?.*?(?:USING \((?P<using>.*?)\))?(?: WITH CHECK \((?P<check>.*?)\))?;',
    re.IGNORECASE | re.DOTALL,
)

FUNCTION_BLOCK_RE = re.compile(
    r"^\[functions\.(?P<name>[^\]]+)\]\s*(?P<body>.*?)(?=^\[functions\.|\Z)",
    re.IGNORECASE | re.DOTALL | re.MULTILINE,
)

PUBLIC_GRANT_RE = re.compile(
    r"grant\s+execute\s+on\s+function\s+(?P<fn>[a-zA-Z0-9_\.]+)\((?P<args>.*?)\)\s+to\s+(?P<roles>.+?);",
    re.IGNORECASE,
)

ALLOWED_PUBLIC_FUNCTION_PREFIXES = (
    "public.get_public_",
    "public.create_public_",
    "public.find_public_",
    "public.validate_public_",
    "public.increment_public_",
    "public.cancel_public_",
)

PUBLIC_AUTH_FUNCTION_HINTS = (
    "verify_",
    "set_",
    "check_",
)

INTENTIONAL_PUBLIC_READ_TABLES = {
    "app_settings",
    "business_hours",
    "delivery_areas",
    "delivery_pricing_tiers",
    "loyalty_rewards",
    "product_option_groups",
    "product_options",
    "restaurant_tables",
}

EXPECTED_STOREFRONT_WRITE_TABLES = {
    "cart_sessions",
    "customers",
    "leads",
    "loyalty_redemptions",
    "order_items",
    "orders",
}

PUBLIC_WEBHOOK_HINTS = (
    "webhook",
    "pix",
    "payment",
    "checkout",
    "portal",
    "public",
    "scanner",
    "import",
    "polling",
    "order-actions",
)

HIGH_RISK_FUNCTION_HINTS = (
    "admin",
    "staff",
    "manage",
    "support",
    "internal",
)


def relevant_files(root: Path, include_migrations: bool, include_archive: bool) -> Iterable[Path]:
    seen: set[Path] = set()

    schema_dump = root / "schema_dump.sql"
    config_toml = root / "supabase" / "config.toml"
    for path in (schema_dump, config_toml):
        if path.exists():
            seen.add(path)
            yield path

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


def classify_public_function(fn_name: str) -> tuple[str, str] | None:
    normalized = fn_name.lower()
    if normalized.startswith(ALLOWED_PUBLIC_FUNCTION_PREFIXES):
        return None
    if any(hint in normalized for hint in PUBLIC_AUTH_FUNCTION_HINTS):
        return ("medium", "public auth helper requires explicit enumeration and abuse review")
    return ("high", "function executable by guest/public role")


def classify_verify_jwt_function(name: str) -> tuple[str, str]:
    lowered = name.lower()
    if any(hint in lowered for hint in HIGH_RISK_FUNCTION_HINTS):
        return ("high", "JWT disabled on privileged/internal-sounding edge function; alternate auth must be explicit")
    if any(hint in lowered for hint in PUBLIC_WEBHOOK_HINTS):
        return ("medium", "JWT disabled on public ingress function; verify signature or shared-secret protection exists")
    return ("medium", "JWT disabled on edge function; review how calls are authenticated or constrained")


def scan_public_grants(path: Path, text: str) -> list[Finding]:
    findings: list[Finding] = []
    for match in PUBLIC_GRANT_RE.finditer(text):
        roles = match.group("roles").lower()
        if "anon" not in roles and "public" not in roles:
            continue

        fn_name = match.group("fn")
        classification = classify_public_function(fn_name)
        if classification is None:
            continue

        severity, note = classification
        findings.append(
            Finding(
                category="public-grant",
                file=path,
                line=line_number_for_offset(text, match.start()),
                text=match.group(0).strip(),
                severity=severity,
                note=note,
            )
        )
    return findings


def scan_policies(path: Path, text: str) -> list[Finding]:
    findings: list[Finding] = []
    for match in POLICY_RE.finditer(text):
        role = (match.group("role") or "").lower()
        action = match.group("action").upper()
        table = match.group("table").lower()
        using = (match.group("using") or "").strip()
        check = (match.group("check") or "").strip()
        name = match.group("name")

        if role == "service_role":
            continue

        unconditional = using.lower() == "true" or check.lower() == "true"
        if not unconditional:
            continue

        if action == "SELECT":
            if table in INTENTIONAL_PUBLIC_READ_TABLES:
                continue
            findings.append(
                Finding(
                    category="public-select-policy",
                    file=path,
                    line=line_number_for_offset(text, match.start()),
                    text=f"{name} on {table}",
                    severity="medium",
                    note="public read policy is not in the common storefront allowlist and should be reviewed",
                )
            )
            continue

        if table in EXPECTED_STOREFRONT_WRITE_TABLES:
            findings.append(
                Finding(
                    category="public-storefront-mutation-review",
                    file=path,
                    line=line_number_for_offset(text, match.start()),
                    text=f"{name} on {table}",
                    severity="medium",
                    note="public storefront write path may be intentional; confirm validation, rate limits, abuse controls, and ownership checks elsewhere",
                )
            )
            continue

        findings.append(
            Finding(
                category="broad-mutation-policy",
                file=path,
                line=line_number_for_offset(text, match.start()),
                text=f"{name} on {table}",
                severity="high",
                note="mutation policy appears unconditional and is not part of the common storefront write allowlist",
            )
        )
    return findings


def scan_verify_jwt_blocks(path: Path, text: str) -> list[Finding]:
    findings: list[Finding] = []
    if path.name != "config.toml":
        return findings

    for match in FUNCTION_BLOCK_RE.finditer(text):
        body = match.group("body")
        if not re.search(r"verify_jwt\s*=\s*false", body, re.IGNORECASE):
            continue

        function_name = match.group("name")
        severity, note = classify_verify_jwt_function(function_name)
        findings.append(
            Finding(
                category="verify-jwt-false",
                file=path,
                line=line_number_for_offset(text, match.start()),
                text=f"[functions.{function_name}]",
                severity=severity,
                note=note,
            )
        )
    return findings


def scan_function_smells(path: Path, text: str) -> list[Finding]:
    findings: list[Finding] = []
    lines = text.splitlines()

    for idx, line in enumerate(lines, start=1):
        lowered = line.lower()
        if "coalesce(max(" in lowered and "+ 1" in lowered:
            findings.append(
                Finding(
                    category="max-plus-one-counter",
                    file=path,
                    line=idx,
                    text=line.strip(),
                    severity="medium",
                    note="counter allocation may race under concurrency and deserves a transactional review",
                )
            )
    return findings


def scan_file(path: Path) -> list[Finding]:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []

    findings: list[Finding] = []
    findings.extend(scan_public_grants(path, text))
    findings.extend(scan_policies(path, text))
    findings.extend(scan_verify_jwt_blocks(path, text))
    findings.extend(scan_function_smells(path, text))
    return findings


def render_markdown(findings: list[Finding], root: Path, include_migrations: bool) -> str:
    out: list[str] = [
        "# Supabase Public Surface Scan",
        "",
        f"Root: `{root}`",
        f"- Mode: `{'current+history' if include_migrations else 'current-state-first'}`",
        "",
    ]

    if not findings:
        out.append("No heuristic findings detected.")
        return "\n".join(out)

    buckets: dict[str, list[Finding]] = {}
    for finding in findings:
        buckets.setdefault(finding.category, []).append(finding)

    for category in sorted(buckets):
        out.append(f"## {category}")
        out.append("")
        for finding in buckets[category]:
            rel = finding.file.relative_to(root)
            out.append(
                f"- `{rel}:{finding.line}` [{finding.severity}] `{finding.text}`"
            )
            out.append(f"  - {finding.note}")
        out.append("")

    out.append("## Notes")
    out.append("")
    out.append("- Current-state-first mode prefers `schema_dump.sql` and `supabase/config.toml`.")
    out.append("- Expected public storefront reads and writes are triaged separately to reduce false alarms.")
    out.append("- `verify_jwt = false` is grouped by edge function block and classified by likely exposure profile.")
    out.append("- This is a heuristic scan, not a proof of exploitability.")
    return "\n".join(out)


def render_json(findings: list[Finding], root: Path, include_migrations: bool) -> str:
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
    parser = argparse.ArgumentParser(description="Scan Supabase public surface for common vibe-coded security smells.")
    parser.add_argument("root", nargs="?", default=".", help="Repository root")
    parser.add_argument("--output", "-o", help="Write report to file")
    parser.add_argument("--format", choices=("md", "json"), default="md")
    parser.add_argument("--include-migrations", action="store_true", help="Also scan migrations history")
    parser.add_argument("--include-archive", action="store_true", help="Include archive migration folder when scanning history")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    findings: list[Finding] = []
    for file_path in relevant_files(root, args.include_migrations, args.include_archive):
        findings.extend(scan_file(file_path))

    findings.sort(key=lambda item: (item.category, str(item.file), item.line, item.text))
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
