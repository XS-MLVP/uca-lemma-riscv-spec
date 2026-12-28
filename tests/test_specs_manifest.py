"""Verify bundled official RISC-V PDFs exist, look valid, and match recorded SHA-256 digests."""

import hashlib
from pathlib import Path
import sys

import yaml


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def test_index_entries_and_pdf_checksums():
    from uca_lemma_riscv_spec import find_specs, load_index, pdf_dir, spec_path

    entries = load_index()
    assert len(entries) >= 7
    seen_ids = set()
    for entry in entries:
        assert entry["license"] == "CC-BY-4.0"
        assert entry["id"] not in seen_ids
        seen_ids.add(entry["id"])
        path = spec_path(entry["id"])
        assert path.is_file() and path.parent == pdf_dir()
        data = path.read_bytes()
        assert data.startswith(b"%PDF-"), f"{path.name} is not a valid PDF"
        assert len(data) == entry["bytes"], f"{path.name} size mismatch"
        digest = hashlib.sha256(data).hexdigest()
        assert digest == entry["sha256"], f"{path.name} sha256 mismatch"

    assert any(e["id"] == "riscv-aia" for e in find_specs("aia"))
    assert any(e["id"] == "riscv-reri" for e in find_specs("reri"))
    assert any(e["id"] == "riscv-isa-manual" for e in find_specs("zicbom"))


def test_bundled_skill_api_entry_point_and_cli(capsys):
    import importlib
    import json
    import tomllib
    import uca_lemma_riscv_spec as rspec
    from uca_lemma_riscv_spec import cli

    pj = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    skill_eps = pj["project"]["entry-points"]["ucagent.skill_packages"]
    assert list(skill_eps) == ["uca-lemma-riscv-spec"]
    mod_name, fn_name = skill_eps["uca-lemma-riscv-spec"].split(":")
    sroot = getattr(importlib.import_module(mod_name), fn_name)()
    assert sroot == rspec.skill_root() and sroot.is_dir()

    assert rspec.list_skills() == ["uca-lemma-riscv-spec"]
    res = rspec.query_skill()
    assert res["ok"] is True and res["sections"] and "riscv-isa-manual" in res["content"]
    sec = rspec.read_skill(section="2")
    assert "快速接口与 CLI 调用" in sec
    assert rspec.query_skill(section="999")["ok"] is False

    assert cli.main(["skill", "--list"]) == 0
    assert "uca-lemma-riscv-spec" in capsys.readouterr().out
    assert cli.main(["list", "--topic", "aia", "--json"]) == 0
    listed = json.loads(capsys.readouterr().out)
    assert any(item["id"] == "riscv-aia" for item in listed)
    assert cli.main(["path", "riscv-aia"]) == 0
    assert capsys.readouterr().out.strip().endswith("riscv-interrupts-20250312.pdf")
