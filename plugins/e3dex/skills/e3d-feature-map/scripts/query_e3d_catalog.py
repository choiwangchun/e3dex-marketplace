#!/usr/bin/env python3
"""Query the offline E3D 2.10 feature catalog. Requires Python 3.9+."""

import argparse
import json
import sys
from pathlib import Path


CATALOG = Path(__file__).resolve().parents[1] / "references" / "e3d-catalog-compact.json"
TIERS = {1: "tier1Apis", 2: "tier2PmlGroups", 3: "tier3Exes"}
SAMPLE_SIZE = 6


def command_records(data):
    index = data["uicCommands"]
    for namespace, commands in index["namespaces"].items():
        for key, variants in commands.items():
            yield {"key": key, "namespace": namespace,
                   "bindings": [dict(zip(index["columns"], row)) for row in variants]}


def alias_records(data):
    for source in data["callAliases"]:
        for alias in source["definitions"]:
            yield {**alias, "path": source["path"], "scope": source["scope"],
                   "domains": source["domains"]}


def search_records(data):
    for section in ("domains", "modules", *TIERS.values()):
        for row in data[section]:
            yield section, row
    for row in command_records(data):
        yield "uicCommands", row
    for row in alias_records(data):
        yield "callAliases", row
    for group in data["dataFormats"]:
        for fmt in group["formats"]:
            yield "dataFormats", {"category": group["category"], **fmt}


def strings(value):
    if isinstance(value, dict):
        for item in value.values():
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif value is not None:
        yield str(value)


def record_title(section, row):
    if section == "domains":
        return row["id"] + " " + row["name"]
    if section == "modules":
        return str(row["number"]) + " " + row["name"]
    if section == "tier1Apis":
        return row["type"] + "." + row["member"]
    if section == "tier2PmlGroups":
        return row["domain"] + " " + row["capability"]
    if section == "uicCommands":
        return row["key"]
    if section == "callAliases":
        return row["name"] + " (" + row["scope"] + ")"
    if section == "dataFormats":
        return row["suffix"]
    return row["path"]


def search(data, query, limit):
    needle = query.casefold()
    hits = []
    for section, row in search_records(data):
        matches = [s for s in strings(row) if needle in s.casefold()]
        if not matches:
            continue
        title = record_title(section, row).casefold()
        rank = (needle != title, needle not in title,
                all(needle != value.casefold() for value in matches))
        hits.append((rank, {"section": section, "matched": matches[0], "record": row}))
    hits.sort(key=lambda hit: hit[0])
    return {"query": query, "total": len(hits), "results": [item for _, item in hits[:limit]]}


def in_domain(domains, requested):
    return any(d.split(".")[0] == requested for d in domains)


def sample_commands(data, modules, domain=None):
    direct, shared = [], []
    for cmd in command_records(data):
        matches = [b for b in cmd["bindings"] if domain and in_domain(b["domains"], domain)]
        if matches:
            direct.append({**cmd, "bindings": matches, "basis": "domain"})
        else:
            matches = [b for b in cmd["bindings"] if modules.intersection(b["module"])]
            if matches:
                shared.append({**cmd, "bindings": matches, "basis": "module placement"})
    return (direct + shared)[:SAMPLE_SIZE]


def domain_details(data, domain):
    domain_id = domain["id"]
    names = set(domain["modules"])
    modules = [m for m in data["modules"] if m["name"] in names]
    if domain.get("policy") == "admin-excluded":
        return {
            **domain, "modules": modules,
            "tier1Apis": [], "tier2PmlGroups": [], "callAliases": [],
            "tier3Exes": [], "sampleCommands": [],
        }
    # Report the actual batch target separately from the registry executable.
    launch_files = {}
    for module in modules:
        if module["launchPath"]:
            paths = [module["launchPath"].split(" ", 1)[0], *module["launchers"]]
            for path in paths:
                launch_files.setdefault(path.casefold(), []).append(module["name"])
    programs = []
    for program in data["tier3Exes"]:
        if program.get("adminExcluded"):
            continue
        via = launch_files.get(program["path"].casefold(), [])
        direct = in_domain(program["domains"], domain_id)
        if direct or via:
            programs.append({**program, "domainRecord": direct, "launchFor": via})
    return {
        **domain, "modules": modules,
        "tier1Apis": [a for a in data["tier1Apis"] if in_domain(a["domains"], domain_id)],
        "tier2PmlGroups": [g for g in data["tier2PmlGroups"] if in_domain([g["domain"]], domain_id)],
        "callAliases": [a for a in alias_records(data) if in_domain(a["domains"], domain_id)],
        "tier3Exes": programs, "sampleCommands": sample_commands(data, names, domain_id),
    }


def summary(data):
    fields = ("id", "name", "recordCount", "primaryTiers", "skills")
    rows = []
    for d in data["domains"]:
        row = {k: d[k] for k in fields}
        if "policy" in d:
            row["policy"] = d["policy"]
        rows.append(row)
    return {"meta": data["meta"], "domains": rows}


def scalar(value):
    if value is None:
        return "unknown"
    if isinstance(value, bool):
        return str(value).lower()
    return str(value)


def print_details(value, indent=""):
    """Print nested records while preserving signatures and binding variants."""
    if isinstance(value, list):
        if not value:
            print(indent + "(none)")
        for index, item in enumerate(value):
            if index and isinstance(item, dict):
                print()
            print_details(item, indent)
    elif isinstance(value, dict):
        for key, item in value.items():
            if isinstance(item, list) and all(not isinstance(x, (dict, list)) for x in item):
                print(f"{indent}{key}: {', '.join(map(scalar, item)) or '(none)'}")
            elif isinstance(item, (dict, list)):
                print(f"{indent}{key}:")
                print_details(item, indent + "  ")
            else:
                print(f"{indent}{key}: {scalar(item)}")
    else:
        print(indent + scalar(value))


def nonnegative(text):
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("limit must be zero or greater")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--summary", action="store_true", help="show all domain record counts (default)")
    mode.add_argument("--domain", metavar="ID", help="show full domain details, e.g. D09")
    mode.add_argument("--module", metavar="NUMBER_OR_NAME", help="look up a registered module")
    mode.add_argument("--search", metavar="KEYWORD", help="case-insensitive substring across catalog records")
    mode.add_argument("--tier", type=int, choices=TIERS, help="list every entry for this tier")
    parser.add_argument("--limit", type=nonnegative, default=25, help="maximum search results (default 25)")
    parser.add_argument("--json", action="store_true", help="write machine-readable UTF-8 JSON")
    argv = sys.argv[1:]
    if "--search" in argv:
        pos = argv.index("--search")
        # A single-dash E3D switch such as -filezone is a searchable keyword.
        if pos + 1 < len(argv) and argv[pos + 1].startswith("-") and not argv[pos + 1].startswith("--"):
            argv[pos:pos + 2] = ["--search=" + argv[pos + 1]]
    args = parser.parse_args(argv)
    try:
        with CATALOG.open(encoding="utf-8") as stream:
            data = json.load(stream)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        parser.exit(1, f"Could not read {CATALOG.name}: {exc}\n")

    if args.domain is not None:
        domain = next((d for d in data["domains"] if d["id"] == args.domain.strip().upper()), None)
        if domain is None:
            parser.error("unknown domain (use --summary to list D00 through D15)")
        result = domain_details(data, domain)
    elif args.module is not None:
        key = args.module.strip().casefold()
        module = next((m for m in data["modules"] if key in (m["name"].casefold(), str(m["number"]))), None)
        if module is None:
            parser.error("unknown module number or name")
        result = {**module, "sampleCommands": sample_commands(data, {module["name"]})}
    elif args.search is not None:
        query = args.search.strip()
        if not query:
            parser.error("--search requires a nonempty keyword")
        result = search(data, query, args.limit)
    elif args.tier:
        result = [row for row in data[TIERS[args.tier]] if not row.get("inventoryOnly")]
    else:
        result = summary(data)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif isinstance(result, dict) and "meta" in result:
        meta = result["meta"]
        print(f"E3D {meta['version']} | {meta['totalFiles']:,} files | {meta['stockOemRecords']:,} stock/OEM records")
        print(f"Stock UIC resolution {meta['stockUicResolutionPercent']}% | runtimeVerified=false\n")
        print("Domain  Records  Name")
        for row in result["domains"]:
            print(f"{row['id']:<6} {row['recordCount']:>7,}  {row['name']}")
    elif args.search is not None:
        print(f"{result['total']} matches, showing {len(result['results'])}")
        for hit in result["results"]:
            title = record_title(hit["section"], hit["record"])
            detail = "" if hit["matched"] == title else " | " + hit["matched"]
            print(f"[{hit['section']}] {title}{detail}")
    else:
        print_details(result)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
