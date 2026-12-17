# Flight Recorder Data Extraction

将 Flight Recorder 的逐帧飞行 CSV 转换为当前 R 分析使用的飞行表现长表。

当前 R 使用的 `LMM_analysis_clean_final/Final_data/ft_data_long_cutting_distance.csv` 对应本目录主脚本输出的 `ft_data_long_cutting_distbase.csv`（改名/复制后使用）。

## 文件

| 文件 | 作用 |
|---|---|
| `________mian_______data_extraction.py` | 主入口：遍历被试/飞行文件，调用各函数并写出长表和短表 |
| `variables.py` | 被试 ID、FT 条件、目标会话文件列表、输入根目录 |
| `functions/__F__df_read_proce.py` | `read_process()`：读取原始 CSV，处理重复时间点，截断末尾不足 10 行的记录，转换时间为相对秒数 |
| `functions/wp_df_list_froming.py` | 捕获 WP1–WP6 最近点，补充 WP0.5/WP6.5，生成 `land_s_n` |
| `functions/path_deviation_calculating_cut_distancebase.py` | 核心计算：按 1 km 距离切割每个 stage，计算全部飞行 DV |

## 输入

原始 CSV 不在本脚本库中，需要放到 `variables.py` 指定的 `base_directory`。

- 原始数据目录在 `variables.py` 的 `base_directory` 中设置（当前为 `D:\data_flight\Data`），目录结构：

  ```text
  <base_directory>/<ID>/FT/<ID>_FT_*.csv
  ```

- 输出目录在主脚本的 `csv_file_path` 中设置（当前为 `D:\data_flight\Data\data_extraction`），该目录需已存在。
- 原始 CSV 至少需要以下字段：

  ```text
  Milliseconds, Latitude, Longitude, Altitude, IsOnGround,
  ThrottleLeverPosition1, PropellerLeverPosition1
  ```

## 运行

从包含 `flight_recorder` 的项目根目录运行：

```powershell
cd D:\DS_workplace\stress_piloting_paper
python -m flight_recorder.________mian_______data_extraction
```

依赖：`pandas`、`numpy`、`scipy`。运行前先确认原始数据目录和输出目录存在。

## 输出

主脚本输出：

- `ft_data_long_cutting_distbase.csv`：长表，每行对应一个 `ID × condition × action × stage × cut_line`
- `ft_data_short_cutting_distbase.csv`：按 `ID × condition × action` 汇总后的短表

长表字段：

| 字段 | 含义 |
|---|---|
| `ID`, `condition`, `action` | 被试、条件（FT）、会话（L1–L6/T1/T2） |
| `stage` | 航段（WP0.5_WP1 … WP6_WP6.5） |
| `cut_line` | stage 内归一化位置（-1 到 1）；每个 stage 按约 1 km 切割 |
| `path_rmse` | 实际轨迹到航点间理想航线的水平 RMSE（大圆距离） |
| `normalize_deviation` | 时间加权平均水平偏差，除以阶段持续时间 |
| `alt_deviation` | 时间加权平均高度偏差（基于 `Altitude`） |
| `jerk`, `jerk_HP`, `jerk_LP` | 基于高度变化的 jerk；无滤波、高通、低通版本，按子段时长归一化 |
| `land_s_n` | 航点捕获/着陆成功标记 |

## 错误编码

输出中的 `777778`、`777779`、`999`、`777` 等是**切割后的单个 cut segment** 留下的无效标记（例如子段点数不足、持续时间为 0）。它们不是整次飞行的缺失标记；R 分析时应只删除对应的 cut-segment 行，不应删除整个 stage 或整个 `ID × action`。
