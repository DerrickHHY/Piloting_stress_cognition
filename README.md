# Stress Piloting Paper: Analysis Pipeline

本目录是论文分析代码和已处理数据的 GitHub 准备版，包含三个相互衔接的部分：

```text
github_pre/
├── paradigm_extraction/       # 认知任务原始数据 → trial-level 认知数据
├── flight_recorder/           # 飞行录制原始数据 → 飞行表现长表
├── LMM_analysis_clean_final/  # 认知随机效应提取 + 飞行表现 LMM
└── README.md
```

原始 Psychopy 数据和原始 Flight Recorder CSV 不在本仓库中；`LMM_analysis_clean_final/Final_data/` 和 `RE_results/` 提供进入最终 LMM 所需的数据文件。

## 1. 子文件夹功能

### `paradigm_extraction/`

认知任务原始数据的整理脚本。

- 最终 R 流程使用的核心脚本：
  - `N_Back_script_full.py`：读取 `_P_NB_FULL.csv`，生成 Dual N-back trial-level 数据。
  - `STROOP_full.py`：读取 `_P_STR.csv`，生成 Stroop trial-level 数据。
  - `variables.py`：被试 N1–N40、条件 CC/CS、原始输入目录配置。
- 旧版/非最终流程脚本：
  - `N_Back_script.py`、`STROOP_script.py`：旧版 block-level 汇总。
  - `merg_df.py`：给旧版 block-level `Stroop.csv` 添加 overall 行。
  - `PRL_script.py`：PRL 任务提取；最终分析不使用 PRL。
  - `testing.py`：调试脚本。
  - `________mian_______paradigam.py`：旧版总入口，当前不是最终 trial-level 数据的主驱动。
- 输出对应关系：
  - N-back：脚本当前写出 `Nback_full_full.csv`，最终 R 读取 `Nback_full.csv`（需重命名/复制）。
  - Stroop：脚本写出 `Stroop_full.csv`，文件名与最终 R 一致。
- 详细说明见 [`paradigm_extraction/README.md`](paradigm_extraction/README.md)。

### `flight_recorder/`

Flight Recorder 逐帧数据的整理脚本，将原始飞行 CSV 转换为飞行表现长表和短表。

- `________mian_______data_extraction.py`：主入口，遍历被试与飞行文件并写出结果。
- `variables.py`：被试、FT 条件和原始数据目录配置。
- `functions/__F__df_read_proce.py`：读取和预处理原始逐帧 CSV。
- `functions/wp_df_list_froming.py`：识别 WP1–WP6、WP0.5 和 WP6.5。
- `functions/path_deviation_calculating_cut_distancebase.py`：按约 1 km 距离切割 stage，计算 `path_rmse`、`normalize_deviation`、`jerk*`、`alt_deviation` 等 DV。
- 主输出：
  - `ft_data_long_cutting_distbase.csv` → 最终 R 使用名 `ft_data_long_cutting_distance.csv`
  - `ft_data_short_cutting_distbase.csv`
- 错误编码（如 `777778`、`777779`、`999`）作用于单个 cut-segment；R 清洗时只删除对应行，不删除整个 stage 或整个 `ID × action`。
- 详细说明见 [`flight_recorder/README.md`](flight_recorder/README.md)。

### `LMM_analysis_clean_final/`

最终统计分析脚本，包含上游认知随机效应提取、主分析和敏感性分析。

- 认知随机效应提取：
  - `N_back_RE.R`：读取 `Final_data/Nback_full.csv`，拟合 Dual N-back 最终 RT 模型，输出 `RE_results/NBack_re.csv`，并报告部分 eta²、R²、ICC 和 bootstrap SNR。
  - `Stroop_RE.R`：读取 `Final_data/Stroop_full.csv`，拟合 Stroop 最终 RT 模型，输出 `RE_results/Stroop_re.csv`，并报告部分 eta²、R²、ICC 和 bootstrap SNR。
- 主分析：
  - `Main_FT_Cog.Rmd`：结构 C；`path_rmse` 为主要 DV，`normalize_deviation` 为次要 DV；四个认知变量；L1~T2；全部 7 个 stage。
- 敏感性分析：
  - `sensitivity_analysis.Rmd`：A–F 结构、四个/两个认知变量、WP3 前后 stage 范围。
- 图形：
  - `Plot_is_hardxN_dual_condi.R`：重拟合主分析 `path_rmse` 的 C 模型，在参考阶段 WP0.5_WP1、平均 session 和其他认知斜率均值处绘制 `is_hard × N_dual_condi` 简单斜率，输出工作区根目录的 `is_hardxN_dual_condi.tiff`。
- 数据：
  - `Final_data/ft_data_long_cutting_distance.csv`
  - `Final_data/Nback_full.csv`
  - `Final_data/Stroop_full.csv`
  - `RE_results/NBack_re.csv`
  - `RE_results/Stroop_re.csv`
- 当前快照还包含已生成的主分析 HTML 和主分析结果 CSV；敏感性分析结果在运行脚本后生成。
- 详细说明见 [`LMM_analysis_clean_final/README.md`](LMM_analysis_clean_final/README.md)。

## 2. 子文件夹之间的关联

整体数据流：

```text
认知任务原始 CSV
        │
        ▼
paradigm_extraction
        │  Nback_full.csv / Stroop_full.csv
        ▼
LMM_analysis_clean_final/N_back_RE.R
LMM_analysis_clean_final/Stroop_RE.R
        │
        ▼
LMM_analysis_clean_final/RE_results/NBack_re.csv
LMM_analysis_clean_final/RE_results/Stroop_re.csv
        │
        │                    Flight Recorder 原始 CSV
        │                              │
        │                              ▼
        │                       flight_recorder
        │                              │
        │                              ▼
        │                  ft_data_long_cutting_distance.csv
        │                              │
        └──────────────┬───────────────┘
                       ▼
             LMM_analysis_clean_final
             ├── Main_FT_Cog.Rmd
             └── sensitivity_analysis.Rmd
```

对应关系：

- `paradigm_extraction` 生成认知 trial-level 数据，是 `N_back_RE.R` 和 `Stroop_RE.R` 的直接上游。
- `N_back_RE.R` / `Stroop_RE.R` 生成 `RE_results/`，其中的认知随机斜率是 `Main_FT_Cog.Rmd` 和 `sensitivity_analysis.Rmd` 的 Level 2 预测变量。
- `flight_recorder` 生成飞行表现长表，是最终 LMM 的飞行结局数据来源。
- `LMM_analysis_clean_final/Final_data` 是三个上游文件的最终整理位置；`Final_data` 中的认知文件和飞行文件是命名后的已处理数据。

## 3. 整体分析流程

1. **整理认知原始数据**
   - 从原始 PsychoPy 文件提取 N-back 和 Stroop trial-level 数据。
   - 获得 `Nback_full.csv` 和 `Stroop_full.csv`。
   - 将其放入 `LMM_analysis_clean_final/Final_data/`。

2. **提取认知随机效应**
   - Dual N-back：拟合
     `RT_A_bct ~ condition + order:condition + block + (1 + block + block:condition | ID)`
   - Stroop：拟合
     `resp.rt_bct ~ order + congruent + condition + (1 + condition | ID)`
   - 输出被试级随机效应到 `RE_results/NBack_re.csv` 和 `RE_results/Stroop_re.csv`。

3. **整理飞行原始数据**
   - 使用 `flight_recorder` 读取 Flight Recorder 逐帧数据。
   - 识别航点并切割 stage，计算飞行表现指标。
   - 生成 `ft_data_long_cutting_distbase.csv`，并按最终命名放入 `LMM_analysis_clean_final/Final_data/ft_data_long_cutting_distance.csv`。

4. **主分析**
   - 使用结构 C：
     ```text
     Y ~ session_num + is_hard * stage
         + is_hard * (N_Block + N_dual_condi + N_sing_condi + S_condi)
         + stage * (N_Block + N_dual_condi + N_sing_condi + S_condi)
         + (1 + session_num + is_hard + stage | ID)
     ```
   - 主要 DV：`path_rmse`；次要 DV：`normalize_deviation`。
   - 四个认知变量全部进入模型；L1~T2；全部 7 个 stage。
   - 主模型不包含 `session_num × N` 项；该敏感性检查放在敏感性分析中。

5. **敏感性分析**
   - 模型结构 A–F：改变 `session_num × N`、`stage × N`、`is_hard × stage` 以及随机 stage 斜率。
   - 认知变量精简：只保留 `N_Block` 与 `N_dual_condi`。
   - stage 范围：全部 stage（主分析）、WP3 之前、WP3 之后。
   - 敏感性分析结果不用于替代主分析，而是用于检查结论对模型结构和变量集合的稳健性。

## 4. 文件名与路径注意事项

- `paradigm_extraction/N_Back_script_full.py` 当前写出 `Nback_full_full.csv`；最终 R 读取 `Nback_full.csv`，需重命名或复制。
- `flight_recorder` 写出 `ft_data_long_cutting_distbase.csv`；最终 R 读取 `ft_data_long_cutting_distance.csv`，需重命名或复制。
- 原始数据路径写在 `variables.py` 中，当前为本机绝对路径；换环境运行前需要修改。
- `paradigm_extraction` 和 `flight_recorder` 的原始数据不在本仓库中。
- `paradigm_extraction` 的旧版脚本、`PRL_script.py`、`testing.py` 和旧版 block-level 汇总不属于最终 R 流程；其角色见各子文件夹 README。

## 5. 环境

- Python：`pandas`、`numpy`、`scipy`
- R：`lme4`、`lmerTest`、`dplyr`、`tidyr`、`here`、`knitr`、`future`、`future.apply`、`effectsize`、`MuMIn`、`performance`
- 运行 R 分析时，工作目录应设为 `LMM_analysis_clean_final/` 或打开其 `.Rproj`。

## 6. 当前仓库中的数据与结果说明

- 本目录包含已处理的飞行表现数据、认知 trial-level 数据和认知随机效应结果；不包含原始逐帧飞行数据和原始 PsychoPy 数据。
- `LMM_analysis_clean_final/Main_FT_Cog.html` 和 `analysis_outputs/main_C_*.csv` 是当前主分析运行后生成的结果文件。
- 敏感性分析的 HTML/结果在运行 `sensitivity_analysis.Rmd` 后生成。
- 主分析结果中，`N_Block` 沿用原始脚本命名；在当前 `block` 编码下它表示 `single − dual`，并非通常方向上的 `dual − single`。使用和解释该变量时应参见 `LMM_analysis_clean_final/README.md` 与 `N_back_RE.R` 注释。
