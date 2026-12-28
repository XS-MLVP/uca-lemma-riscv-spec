# uca-lemma-riscv-spec

Optional extension package bundling **official, verbatim, CC-BY-4.0 RISC-V specification PDFs** for use with `UCAgent` / `ToffeeUT`.

## Why Separate from `uca-lemma-soc`?

| Package | License | Contents | Role in `ToffeeUT` |
| --- | --- | --- | --- |
| `uca-lemma-soc` | Apache-2.0 | Original YAML constraint cards (zero third-party PDF text) | Orthogonal checks (`lemma_dispositions` / `invariant`), **never** staged into `inputs/` or `basis: confirmed` |
| **`uca-lemma-riscv-spec`** | **CC-BY-4.0** (PDFs) | Official RISC-V International PDF releases + `index.yaml` + `ATTRIBUTION.md` | Normative reference docs suitable for `runtime_options.ut_documents` / `inputs/` (`basis: confirmed`) |

## Install

```bash
# Local editable install
pip install -e .

# From PyPI (once first v0.1.0 release is published)
pip install uca-lemma-riscv-spec
```

## Usage

```python
from uca_lemma_riscv_spec import find_specs, spec_path

print([s["id"] for s in find_specs("aia")])
print(spec_path("riscv-isa-manual"))
```

See [ATTRIBUTION.md](ATTRIBUTION.md) for exact upstream repositories, release tags, licenses, and SHA-256 checksums.

## Agent Skill (Toffee-Style Bundled Skill & API)

Bundled inside the wheel under `src/uca_lemma_riscv_spec/skills/` and registered via `[project.entry-points."ucagent.skill_packages"]`:
- [uca-lemma-riscv-spec](src/uca_lemma_riscv_spec/skills/uca-lemma-riscv-spec/SKILL.md): discovering bundled PDFs, page-traceable citations, normative vs orthogonal lemmas, and CC-BY-4.0 boundaries.

Direct Python & CLI invocation:
```python
import uca_lemma_riscv_spec as rspec

rspec.list_skills()                             # ['uca-lemma-riscv-spec']
rspec.query_skill("uca-lemma-riscv-spec")       # structured dict with sections & content
rspec.read_skill("uca-lemma-riscv-spec", section="2")
```
```bash
uca-lemma-riscv-spec skill --list
uca-lemma-riscv-spec skill --section "2"
uca-lemma-riscv-spec list --topic aia
uca-lemma-riscv-spec path riscv-isa-manual
```
When installed alongside `UCAgent` / `ToffeeUT`, the skill auto-registers into `ListSkill` and can also be queried via `UTProject(action="lemmas", skill="uca-lemma-riscv-spec")`.

## Versioning & Release (UCAgent / Picker Style)

- **Dynamic version via `setuptools-scm`** (`fallback_version = "0.1.0"`, tag pattern `vX.Y.Z`, `local_scheme = "no-local-version"`).
- **PR-label SemVer gate** (`.github/workflows/version.yml` + `.github/scripts/version_policy.py`):
  - Every PR targeting `main` must carry **exactly one** label: `release:patch`, `release:minor`, or `release:major` (first tag `v0.1.0` uses `release:minor` or `release:major`).
  - Merging to `main` pushes the annotated tag and dispatches `.github/workflows/release.yml`.
- **PyPI Trusted Publishing (OIDC)**:
  - No long-lived PyPI API tokens in GitHub Secrets. Register `uca-lemma-riscv-spec` once as a Pending Publisher on PyPI pointing to this repository, `.github/workflows/release.yml`, and environment `pypi` (`permissions: id-token: write`).
- **Verification**:
  ```bash
  python -m pytest -q tests/test_specs_manifest.py
  ```
