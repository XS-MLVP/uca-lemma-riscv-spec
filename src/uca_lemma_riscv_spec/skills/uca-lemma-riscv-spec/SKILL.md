---
name: uca-lemma-riscv-spec
description: 使用 uca-lemma-riscv-spec 查询、定位和引用随包分发的 8 份官方 CC-BY-4.0 RISC-V 规范 PDF，用于 UCAgent / ToffeeUT 规范依据（basis=confirmed）核对与页码追溯，并严格隔离 Apache-2.0 洁净室引理包。
license: CC-BY-4.0
---

# 使用 uca-lemma-riscv-spec 官方规范包

本包内置 8 份未经修改的 RISC-V International 官方 **CC-BY-4.0** 发布版 PDF 及 SHA-256 校验索引，用于为 RISC-V 模块验证提供可核验的规范依据（可放入 `runtime_options.ut_documents` / `inputs/` 支持 `basis: confirmed`）。

## 快速接口与 CLI 调用

```python
import uca_lemma_riscv_spec as rspec

rspec.find_specs("aia")                           # 按主题检索规范元数据
rspec.spec_path("riscv-isa-manual")               # 返回校验过的 PDF 绝对路径
rspec.query_skill("uca-lemma-riscv-spec")         # 直接读取本技能（支持 section="2"）
```

CLI 直接调用：

```bash
uca-lemma-riscv-spec skill --list
uca-lemma-riscv-spec skill --section "2"
uca-lemma-riscv-spec list --topic iommu
uca-lemma-riscv-spec path riscv-isa-manual
```

在 `UCAgent` / `ToffeeUT` 中：安装后自动通过 `ucagent.skill_packages` 暴露给工作流 `ListSkill` / `ReadTextFile`，也可通过 `UTProject(action="lemmas", skill="uca-lemma-riscv-spec")` 直接读取本技能。

## 8 份官方 PDF 主题索引

| Spec ID | 覆盖主题 | 典型对应引理包 |
|---|---|---|
| `riscv-isa-manual` | 非特权/特权 ISA、CSR、MMU (`Sv39/48/57`, `H`, `PBMT`, `Svnapot`)、PMP/`Smepmp`、Pointer Masking、RVV、CBO、RVWMO、Sstc | `riscv-csr`, `riscv-mmu`, `riscv-mem`, `riscv-inst`, `riscv-vec`, `riscv-cbo`, `riscv-pmp`, `io-periph` |
| `riscv-norm-rules` | RISC-V ISA 规范性条目抽取对照 | 上述 ISA 相关包 |
| `riscv-aia` | 高级中断架构（`IMSIC`、`APLIC`、`eidelivery`、`eithreshold`、`mmsiaddrcfg`） | `aia` |
| `riscv-debug` | Debug Mode、`dcsr`、DM/JTAG、SBA、`Sdtrig`（`mcontrol6`、`etrigger`、`tmexttrigger`、`itrigger`） | `debug` |
| `riscv-iommu` | RISC-V IOMMU、两级页表、`iohgatp`/`msiptp`、CQ/FQ/PRQ、IOATC | `riscv-iommu` |
| `riscv-reri` | RAS Error Record Register Interface（`UEC > UED > CE`、`mo`、`rdip`、`cec`/`ceco`） | `ras` |
| `riscv-iopmp` | I/O 物理内存保护（IOPMP） | `riscv-pmp`, `riscv-iommu` |
| `riscv-sbi` | Supervisor Binary Interface（SBI） | 系统/固件交互参考 |

## 版权隔离与核验纪律

1. **禁止原文粘贴进 Apache-2.0 引理包**：本包 PDF 均为 `CC-BY-4.0`（见 `ATTRIBUTION.md`），切勿将原文段落直接复制到 `uca-lemma-soc` 的 YAML 卡片中；抽象成通用引理时须用原创表述。
2. **页码与版本可追溯**：用 PDF 作为 `basis: confirmed` 依据时，在 `docs/spec/verification/*-line-map.md` 中引用具体 PDF 文件名、发布 tag 与页码/章节号。
3. **完整性自检与发版**：更新 PDF 时须同步刷新 `src/uca_lemma_riscv_spec/index.yaml`（`bytes`、`sha256`、上游 tag/URL）与 `ATTRIBUTION.md`，并运行 `python -m pytest -q tests/test_specs_manifest.py`；发版 PR 携带 `release:patch|minor|major` 标签。
