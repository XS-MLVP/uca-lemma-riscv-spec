"""Command-line interface for querying uca-lemma-riscv-spec skills and official RISC-V PDFs."""

from __future__ import annotations

import argparse
import json
import sys

from . import find_specs, list_skills, query_skill, skill_path, spec_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="uca-lemma-riscv-spec",
        description="Query uca-lemma-riscv-spec skills and bundled CC-BY-4.0 RISC-V PDFs.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sk = sub.add_parser("skill", help="Inspect or read bundled SKILL.md documents")
    sk.add_argument("--list", action="store_true", help="List bundled skill names")
    sk.add_argument("--name", default=None, help="Skill name (defaults to uca-lemma-riscv-spec)")
    sk.add_argument("--section", default=None, help="Optional Markdown heading or 1-based section ID")
    sk.add_argument("--path", action="store_true", help="Print the SKILL.md filesystem path")
    sk.add_argument("--json", action="store_true", help="Emit JSON output")

    ls = sub.add_parser("list", help="List bundled RISC-V PDFs, optionally filtered by topic")
    ls.add_argument("--topic", default=None, help="Topic tag or spec ID (e.g. aia, iommu, debug)")
    ls.add_argument("--json", action="store_true", help="Emit JSON output")

    pt = sub.add_parser("path", help="Print absolute filesystem path to one bundled PDF")
    pt.add_argument("spec_id", help="Spec ID (e.g. riscv-isa-manual, riscv-aia)")

    args = parser.parse_args(argv)
    try:
        if args.command == "skill":
            if args.list:
                names = list_skills()
                print(json.dumps(names, ensure_ascii=False) if args.json else "\n".join(names))
                return 0
            if args.path:
                p = skill_path(args.name)
                print(json.dumps({"skill": p.parent.name, "path": str(p)}, ensure_ascii=False) if args.json else str(p))
                return 0
            res = query_skill(args.name, section=args.section)
            if args.json:
                print(json.dumps(res, ensure_ascii=False, indent=2))
            elif res["ok"]:
                print(res["content"], end="" if res["content"].endswith("\n") else "\n")
            else:
                print(res["error"], file=sys.stderr)
            return 0 if res["ok"] else 1

        if args.command == "list":
            entries = find_specs(args.topic)
            if args.json:
                print(json.dumps(entries, ensure_ascii=False, indent=2))
            else:
                for entry in entries:
                    print(f"{entry['id']:18s} {entry['license']:9s} {entry['bytes']:>10,d} B  {entry['filename']}")
            return 0

        print(spec_path(args.spec_id))
        return 0
    except KeyError as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
