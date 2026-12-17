# LMM Analysis (Clean Final)

最终版脚本库，包含认知随机效应提取和飞行表现 LMM。主分析只保留结构 C，主要 DV 为 `path_rmse`，次要 DV 为 `normalize_deviation`；其他模型结构放在敏感性分析中。本文件夹提供脚本和所需数据；当前快照还包含主分析生成的 `Main_FT_Cog.html` 和 `analysis_outputs/` 下 CSV，敏感性分析结果在运行后生成。`RE_results/` 中的两个 CSV 是上游认知模型的输出，随库提供。

## 文件

| 文件 | 内容 |
|---|---|
| `Main_FT_Cog.Rmd` | 主分析：结构 C；`path_rmse` 主 DV、`normalize_deviation` 次 DV；四个认知变量；L1~T2；全部 7 个 stage |
| `sensitivity_analysis.Rmd` | 敏感性：A–F 结构、four/two 认知变量、C 结构的 stage 范围 |
| `Plot_is_hardxN_dual_condi.R` | 专用绘图脚本：重拟合主模型 path_rmse 并输出 `is_hard × N_dual_condi` 简单斜率 TIFF |
| `N_back_RE.R` | 简化自 `N_back_RTall.R`：Dual N-Back 最终 RT LMM，输出 `RE_results/NBack_re.csv` |
| `Stroop_RE.R` | 简化自 `STROOP_RT_congruent_new.R`：Stroop 最终 RT LMM，输出 `RE_results/Stroop_re.csv` |
| `Final_data/ft_data_long_cutting_distance.csv` | 飞行表现长表 |
| `Final_data/Nback_full.csv` | Dual N-Back 原始长表 |
| `Final_data/Stroop_full.csv` | Stroop 原始长表 |
| `RE_results/NBack_re.csv` | Dual N-Back 认知随机效应（`N_Intercept`, `N_Block`, `N_dual_condi`, `N_sing_condi`） |
| `RE_results/Stroop_re.csv` | Stroop 认知随机效应（`S_Intercept`, `S_condi`） |

## 运行顺序

用 RStudio 打开 `LMM_analysis_clean_final.Rproj`，或将工作目录设为该文件夹后运行。

先提取认知随机效应（如已有 `RE_results/` 可跳过）：

```powershell
Rscript N_back_RE.R
Rscript Stroop_RE.R
```

再运行分析脚本：

- `Main_FT_Cog.Rmd`：两个 DV 顺序拟合，输出 `is_hard × 认知变量` 表、模型状态和固定效应 CSV。
- `sensitivity_analysis.Rmd`：默认 `N_WORKERS = 6`；内存不足时改为 1。输出结构敏感性、认知变量数量敏感性、stage 范围敏感性表格。
- `Plot_is_hardxN_dual_condi.R`：沿用主分析 C 结构重拟合 path_rmse 模型，在工作区根目录生成/覆盖 `is_hardxN_dual_condi.tiff`。

绘图设定：参考阶段为 WP0.5_WP1，session_num 取样本均值，其他三个认知斜率取样本均值，N_dual_condi 取 10th/50th/90th 百分位；阴影为 95% CI。

## 主模型

```text
DV ~ session_num + is_hard * stage
     + is_hard * (N_Block + N_dual_condi + N_sing_condi + S_condi)
     + stage * (N_Block + N_dual_condi + N_sing_condi + S_condi)
     + (1 + session_num + is_hard + stage | ID)
```

## 敏感性分析

- 结构：A、B、C、D、E、F（C 为参考；每个模型都与主模型相同地保留四个认知变量和全部 stage）
- 认知变量：结构 C 下比较四个变量与 `N_Block` + `N_dual_condi` 两个变量
- stage 范围：结构 C 下比较全部 stage、WP3 之前、WP3 之后
- 不纳入 G（仅随机截距）：省略随机斜率会低估标准误，不适合作为正式敏感性推断；如需查看可把 `G` 加入 `SENS_STRUCTURES`。

## 认知随机效应提取

- Dual N-Back 最终模型：
  `RT_A_bct ~ condition + order:condition + block + (1 + block + block:condition | ID)`
- Stroop 最终模型：
  `resp.rt_bct ~ order + congruent + condition + (1 + condition | ID)`
- 两个脚本保留了原脚本的 `id_list` 顺序反转规则、3 SD 异常值剔除、log 变换和因子对照编码；并输出最终模型、部分 eta²、R²、ICC、随机斜率 bootstrap SNR 和随机效应。
- `N_Block` 沿用旧命名；当前因子编码下它是 `single − dual`（见 `N_back_RE.R` 注释）。

## 数据与变量

- 飞行清洗：按 cut segment 行级剔除错误编码；剔除 N20；保留 L1~T2；保留既有 session 重映射。
- 当前四个认知变量：`N_Block`、`N_dual_condi`、`N_sing_condi`、`S_condi`。
- 主分析 stage 为全部 7 个 stage；`is_hard` 只在 T2 为 1；`session_num` 与 `is_hard` 存在重叠，这是敏感性分析中 A/D 结构值得重点报告的原因。
