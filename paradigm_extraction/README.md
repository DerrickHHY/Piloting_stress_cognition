# Paradigm Extraction

本文件夹保存认知任务（Dual N-back、Stroop、PRL）原始 PsychoPy 数据的上游整理脚本。  
当前最终 R 流程 `LMM_analysis_clean_final` 只需要其中两个 trial-level（试次级）脚本：

- `N_Back_script_full.py`
- `STROOP_full.py`

`variables.py` 提供被试、条件及原始输入目录配置。其余脚本为旧版 block-level 汇总、PRL、调试或已不再被最终 R 流程使用的脚本。

## 与最终 R 脚本的对应关系

| 上游脚本 | 原始输入 | 生成的数据 | 最终 R 脚本 |
|---|---|---|---|
| `N_Back_script_full.py` | `<ID>/<condition>/<ID>_<condition>_P_NB_FULL.csv` | trial-level N-back 数据 | `N_back_RE.R` 读取 `Nback_full.csv` |
| `STROOP_full.py` | `<ID>/<condition>/<ID>_<condition>_P_STR.csv` | trial-level Stroop 数据 | `Stroop_RE.R` 读取 `Stroop_full.csv` |

数据流：

```text
PsychoPy raw files
  ├─ N_Back_script_full.py  →  N-back trial-level CSV  →  N_back_RE.R  →  RE_results/NBack_re.csv
  └─ STROOP_full.py         →  Stroop trial-level CSV  →  Stroop_RE.R  →  RE_results/Stroop_re.csv
```

## 核对结果

- `N_Back_script_full.py` 的输出列为：

  ```text
  RT_V, Corr_V, RT_A, Corr_A, trail_num, ID, condition, action, missing_v, missing_a
  ```

  与 `LMM_analysis_clean_final/Final_data/Nback_full.csv` 的列一致。

- `STROOP_full.py` 的输出列为：

  ```text
  trail_condition, congruent, block, corr, resp.rt, ID, condition, missing
  ```

  与 `LMM_analysis_clean_final/Final_data/Stroop_full.csv` 的列一致。

- **文件名注意**：`N_Back_script_full.py` 当前代码写出的文件名是 `Nback_full_full.csv`，而最终 R 脚本读取的是 `Nback_full.csv`。因此 `Final_data/Nback_full.csv` 应当是把前者的输出重命名/复制后得到的；或者是同一数据在早期版本中直接保存为 `Nback_full.csv`。数据列结构本身是对应的。

- **路径注意**：`variables.py` 中的 `base_directory` 指向本机绝对路径

  ```text
  C:/Users/26060/OneDrive/Desktop/data_flight/Data
  ```

  换机器或在其他目录运行时，需要先修改该路径；本库未包含原始 PsychoPy 数据文件。

- **下游筛选**：`N_Back_script_full.py` 会生成 visual、audio 和 dual 三类 block；最终 `N_back_RE.R` 会先剔除 `visual_block_1/2`，只用 audio/dual 数据进入模型。`STROOP_full.py` 输出全部 trial；`Stroop_RE.R` 会在模型前剔除 `corr == 0` 的 trial。这些筛选发生在 R 脚本中，不在本文件夹的 Python 提取阶段。

## 文件清单

| 文件 | 状态 | 说明 |
|---|---|---|
| `N_Back_script_full.py` | 当前最终流程使用 | 读取 `_P_NB_FULL.csv`，生成 trial-level N-back 数据（8 个 block：visual 1–2、audio 1–2、dual 1–4） |
| `STROOP_full.py` | 当前最终流程使用 | 读取 `_P_STR.csv`，生成 trial-level Stroop 数据（block 1–2） |
| `variables.py` | 共享配置 | 被试列表 N1–N40、条件 CC/CS、`input_directories`；还保留了 flight session 列表等非认知提取所需内容 |
| `N_Back_script.py` | 不使用于最终 R | 旧版 block-level N-back 汇总（`N_back.csv`），不是 `Nback_full.csv` 的来源 |
| `STROOP_script.py` | 不使用于最终 R | 旧版 block-level Stroop 汇总（`Stroop.csv`），不是 `Stroop_full.csv` 的来源 |
| `merg_df.py` | 不使用于最终 R | 给旧版 block-level `Stroop.csv` 添加 `Stroop_Overall` 行 |
| `PRL_script.py` | 不纳入最终分析 | Probabilistic Reversal Learning 的提取脚本；最终分析只包含 Dual N-back 和 Stroop |
| `testing.py` | 调试脚本 | 针对单个 N6 文件的调试输出，不参与正式流程 |
| `________mian_______paradigam.py` | 旧版总入口 | 当前只处理 `_P_NB_FULL.csv` 并调用旧版 block-level `N_Back_script.py`，不生成最终 R 使用的 trial-level `Nback_full.csv` |
| `__pycache__/` | 缓存 | Python 自动生成的字节码缓存，不属于分析流程 |

## 结论

`paradigm_extraction` 是当前 R 脚本所用认知数据的上游处理目录，但最终流程实际对应的核心脚本只有 **`N_Back_script_full.py`**、**`STROOP_full.py`** 和 **`variables.py`**。`N_Back_script_full.py` 与最终文件的列结构匹配，但输出文件名有一个 `Nback_full_full.csv` → `Nback_full.csv` 的命名差异；从原始数据重新提取后需要按最终 R 脚本的文件名整理。其余文件不应被误认为最终 R 流程的 trial-level 数据来源。
