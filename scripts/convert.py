#!/usr/bin/env python3
"""Build and verify the five derived domain lists from scholar-proxy.yaml."""

import argparse
import json
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

ROOT = Path(__file__).resolve().parents[1]
NAME = "scholar-proxy"
LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")


def read_source(path):
    text = path.read_text(encoding="utf-8")
    node = yaml.compose(text, Loader=yaml.SafeLoader)
    if not isinstance(node, yaml.MappingNode) or len(node.value) != 1:
        raise ValueError("Expected one YAML mapping with one payload key")
    data = yaml.safe_load(text)
    items = data.get("payload")
    if not isinstance(items, list) or not items:
        raise ValueError("payload must be a nonempty list")
    exact, suffix = set(), set()
    for i, item in enumerate(items, start=1):
        if not isinstance(item, str) or not item.isascii():
            raise ValueError(f"payload item {i}: expected an ASCII hostname (use IDNA for Unicode)")
        host = item.removeprefix("+.").lower()
        labels = host.split(".")
        if (len(host) > 253 or len(labels) < 2 or labels[-1].isdigit()
                or not all(LABEL.fullmatch(part) for part in labels)):
            raise ValueError(f"Invalid domain at payload item {i}: {item!r}")
        (suffix if item.startswith("+.") else exact).add(host)

    # A parent suffix covers both the parent itself and all descendants.
    def covered(host):
        parts = host.split(".")
        return any(".".join(parts[i:]) in suffix for i in range(1, len(parts)))

    rules = sorted((exact - suffix) | {"+." + host for host in suffix})
    rules = [r for r in rules if not covered(r.removeprefix("+."))]
    print(f"{len(items)} input entries, {len(rules)} unique effective rules")
    return rules


def write_text_files(out, rules):
    exact = [s for s in rules if not s.startswith("+.")]
    suffix = [s[2:] for s in rules if s.startswith("+.")]
    print(f"{len(exact)} exact hosts, {len(suffix)} domain suffixes")
    record = {}
    if exact:
        record["domain"] = exact
    if suffix:
        record["domain_suffix"] = suffix
    source = {"version": 2, "rules": [record]}
    (out / f"{NAME}.json").write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
    rows = ["DOMAIN," + s for s in exact] + ["DOMAIN-SUFFIX," + s for s in suffix]
    (out / f"{NAME}.list").write_text("\n".join(rows) + "\n", encoding="utf-8")
    rows = exact + ["." + s for s in suffix]
    (out / f"{NAME}.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")


def read_json(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["version"] != 2 or len(data["rules"]) != 1:
        raise ValueError(f"Unexpected sing-box schema in {path}")
    rule = data["rules"][0]
    if set(rule) - {"domain", "domain_suffix"}:
        raise ValueError(f"Unexpected sing-box rule in {path}")
    return rule.get("domain", []) + ["+." + d for d in rule.get("domain_suffix", [])]


def check(rules, outputs):
    for label, values in outputs.items():
        if sorted(values) != rules:
            diff = sorted(set(rules).symmetric_difference(values))
            raise ValueError(f"{label}: entries differ or are duplicated: {diff[:10]}")
        print(f"{label} verified: {len(values)}")


def build(root, mihomo, sing_box):
    rules = read_source(root / f"{NAME}.yaml")
    with TemporaryDirectory(dir=root) as tmp:
        out = Path(tmp)
        write_text_files(out, rules)
        canonical = out / "normalized.yaml"
        canonical.write_text(yaml.safe_dump({"payload": rules}), encoding="utf-8")
        mrs = out / f"{NAME}.mrs"
        srs = out / f"{NAME}.srs"
        source = out / f"{NAME}.json"
        decoded_mrs = out / "decoded.txt"
        decoded_srs = out / "decoded.json"

        def run(*args):
            subprocess.run(args, check=True, timeout=90)

        run(mihomo, "convert-ruleset", "domain", "yaml", canonical, mrs)
        run(mihomo, "convert-ruleset", "domain", "mrs", mrs, decoded_mrs)
        run(sing_box, "rule-set", "compile", "--output", srs, source)
        run(sing_box, "rule-set", "decompile", "--output", decoded_srs, srs)
        prefix = {"DOMAIN": "", "DOMAIN-SUFFIX": "+."}
        classic = []
        for line in (out / f"{NAME}.list").read_text().splitlines():
            kind, domain = line.split(",")
            classic.append(prefix[kind] + domain)
        hosts = (out / f"{NAME}.txt").read_text().splitlines()
        check(rules, {
            "LIST": classic,
            "TXT": ["+" + s if s.startswith(".") else s for s in hosts],
            "JSON": read_json(source),
            "SRS": read_json(decoded_srs),
            "MRS": decoded_mrs.read_text().splitlines(),
        })
        # Publish only after both native decoders and the text checks agree.
        for ext in ("list", "txt", "json", "mrs", "srs"):
            name = f"{NAME}.{ext}"
            (out / name).replace(root / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mihomo", default="mihomo")
    parser.add_argument("--sing-box", default="sing-box")
    args = parser.parse_args()
    build(ROOT, args.mihomo, args.sing_box)
