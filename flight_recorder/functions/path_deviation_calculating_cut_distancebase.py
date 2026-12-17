import numpy as np
import pandas as pd
import re
from flight_recorder.functions.wp_df_list_froming import waypoint_cor_capture
from math import radians, sin, cos, sqrt, atan2, degrees
from scipy.interpolate import interp1d
from scipy.signal import butter, filtfilt
from scipy import signal


def calculate_segment_deviation_normalize(df_segment, waypoint_list, wap1_row, wap2_row):
    """
    改进版积分偏差计算（抗采样率影响）
    :param df_segment: 包含 Milliseconds, Longitude, Latitude
    :param waypoint_list: [[t, lat, lon, alt, name], ...]
    :param wap1_row: 起始航路点索引
    :param wap2_row: 结束航路点索引
    :return: 归一化积分偏差值
    """
    df_segment = df_segment.copy()
    df_segment['Milliseconds'] = pd.to_numeric(df_segment['Milliseconds'], errors='coerce')
    df_segment = df_segment.dropna(subset=['Milliseconds'])

    # 如果分段数据为空，返回异常值
    if len(df_segment) == 0:
        return 999.0, 999.0

    # ========== 修改点1：获取分段的时间范围（用于归一化） ==========
    t_min = float(df_segment['Milliseconds'].iloc[0])
    t_max = float(df_segment['Milliseconds'].iloc[-1])
    segment_duration = t_max - t_min

    # 如果持续时间太短（<1ms），返回异常值
    if len(df_segment) == 0:
        return 999.0, 999.0
    if segment_duration <= 0:
        return 999.0, 999.0


    threshold = 0.003  # 经纬度阈值（约300米）
    # 计算时间加权的平均偏差

    # ========== 修改点2：找到分段中距离起点最近的点（用于高度校准） ==========
    # 注意：这里使用分段数据的起点，而不是航点的起点
    begin_alt = float(df_segment['Altitude'].iloc[0])
    begin_t = float(df_segment['Milliseconds'].iloc[0])

    # ========== 修改点3：遍历分段中的每个数据点计算偏差 ==========
    total_weighted_deviation = 0.0
    total_weighted_deviation_alt = 0.0
    prev_t = 0
    prev_dev = 0.0
    prev_dev_alt = 0.0

    # 按时间排序（确保数据有序）
    df_sorted = df_segment.sort_values('Milliseconds').reset_index(drop=True)

    # 存储每行计算结果（用于异常值处理）
    results = []

    for _, row in df_sorted.iterrows():
        t = row['Milliseconds']

        # ========== 修改点4：计算理想路径位置（基于原始航点） ==========
        # 注意：这里使用 waypoint_list 中的原始航点，而不是分段数据
        ref_lon, ref_lat, ref_alt = ideal_path(
            t, waypoint_list, wap1_row, wap2_row,
            begin_alt, begin_t
        )

        row_result = {
            'gap_t': 0,
            'normal_detection': 0,
            'weighted_dev': 0,
            'weighted_dev_alt': 0
        }

        # 检测异常状态（油门和螺旋桨位置）
        if ('ThrottleLeverPosition1' in row.index and
                'PropellerLeverPosition1' in row.index and
                row['ThrottleLeverPosition1'] == 0.5 and
                row['PropellerLeverPosition1'] == 0.5):
            row_result['normal_detection'] = 1
        else:
            row_result['normal_detection'] = 0

        # ========== 修改点5：计算水平偏差 ==========
        current_dev = np.sqrt(
            (row['Longitude'] - ref_lon) ** 2 +
            (row['Latitude'] - ref_lat) ** 2
        )

        # ========== 修改点6：计算垂直偏差（考虑接近目标点时的特殊处理） ==========
        # 计算当前点到目标航点的距离
        distance_target = np.sqrt(
            (row['Longitude'] - float(waypoint_list[wap2_row][2])) ** 2 +
            (row['Latitude'] - float(waypoint_list[wap2_row][1])) ** 2
        )

        if distance_target >= threshold:
            current_dev_alt = abs(row['Altitude'] - ref_alt)
        else:
            # 接近目标点时，高度偏差减去200m（可能是着陆阶段的特殊处理）
            current_dev_alt = abs(row['Altitude'] - ref_alt) - 200
            if current_dev_alt > 0:
                current_dev_alt = current_dev_alt
            else:
                current_dev_alt = 0

        # ========== 修改点7：梯形法积分 ==========
        if prev_t != 0:
            delta_t = t - prev_t
            # 水平偏差积分
            weighted_dev = 0.5 * (prev_dev + current_dev) * delta_t
            total_weighted_deviation += weighted_dev
            row_result['weighted_dev'] = weighted_dev

            # 垂直偏差积分
            weighted_dev_alt = 0.5 * (prev_dev_alt + current_dev_alt) * delta_t
            total_weighted_deviation_alt += weighted_dev_alt
            row_result['weighted_dev_alt'] = weighted_dev_alt

        # 更新状态
        prev_t = t
        prev_dev = current_dev
        prev_dev_alt = current_dev_alt
        row_result['gap_t'] = t - prev_t if prev_t != 0 else 0
        results.append(row_result)

        # ========== 修改点8：异常值处理 ==========
    result_df = pd.DataFrame(results)
    if len(result_df) == 0:
        return 999.0, 999.0

    normalized_deviation, total_weighted_deviation_alt = deviation_total_without_abnormal(result_df, segment_duration)
    return normalized_deviation, total_weighted_deviation_alt

def deviation_total_without_abnormal (result_df, segment_duration):
    abnormal_stage ='None'
    normal_count = (result_df['normal_detection'] == 0).sum()

    abnormal_indices = result_df[result_df['normal_detection'] == 1].index
    abnormal_count = len(abnormal_indices)

    if abnormal_count != 0:
        # 扩展异常标记
        last_abnormal_index = abnormal_indices[-1]
        start_adjustment = last_abnormal_index + 1
        end_adjustment = min(last_abnormal_index + abnormal_count, len(result_df) - 1)
        result_df.loc[start_adjustment:end_adjustment, 'normal_detection'] = 1
        normal_count = (result_df['normal_detection'] == 0).sum()
        abnormal_count = (result_df['normal_detection'] == 1).sum()

        # ========== 修复：检查 sum_t_normal 是否 > 0 ==========
        if normal_count > 0:
            sum_dev_normal = result_df.loc[result_df['normal_detection'] == 0, 'weighted_dev'].sum()
            sum_t_normal = result_df.loc[result_df['normal_detection'] == 0, 'gap_t'].sum()
            sum_dev_alt_normal = result_df.loc[result_df['normal_detection'] == 0, 'weighted_dev_alt'].sum()

            # ✅ 新增：检查 sum_t_normal 是否有效
            if sum_t_normal > 0:
                mean_dev = sum_dev_normal / sum_t_normal
                mean_dev_alt = sum_dev_alt_normal / sum_t_normal

                # 用均值替换异常值
                sum_t_abnormal = result_df.loc[result_df['normal_detection'] == 1, 'gap_t'].sum()
                sum_dev_abnormal = sum_t_abnormal * mean_dev
                sum_dev_alt_abnormal = sum_t_abnormal * mean_dev_alt
                total_weighted_deviation = sum_dev_abnormal + sum_dev_normal
                total_weighted_deviation_alt = sum_dev_alt_normal + sum_dev_alt_abnormal
            else:
                # ✅ 正常数据的 gap_t 总和为 0，无法计算均值
                # 直接使用所有数据的平均值（或使用简单平均）
                print("警告：正常数据的 gap_t 总和为 0，使用所有数据的简单平均值")
                # 方法1：直接使用所有数据（不区分正常/异常）
                total_weighted_deviation = result_df['weighted_dev'].sum()
                total_weighted_deviation_alt = result_df['weighted_dev_alt'].sum()
                abnormal_stage = 'no_time_data'
        else:
            # 没有正常数据
            total_weighted_deviation = 0
            total_weighted_deviation_alt = 0
            abnormal_stage = 'all_abnormal'

    else:  # abnormal_count == 0
        total_weighted_deviation = result_df['weighted_dev'].sum()
        total_weighted_deviation_alt = result_df['weighted_dev_alt'].sum()

    if segment_duration > 0 and total_weighted_deviation > 0:
        normalized_deviation = total_weighted_deviation / segment_duration
    else:
        if abnormal_stage == 'yes':
            normalized_deviation = 888.0
        else:
            normalized_deviation = 999.0
    if segment_duration > 0 and total_weighted_deviation_alt > 0:
        total_weighted_deviation_alt = total_weighted_deviation_alt / segment_duration
    else:
        if abnormal_stage == 'yes':
            total_weighted_deviation_alt = 888.0
        else:
            total_weighted_deviation_alt = 999.0
    return normalized_deviation, total_weighted_deviation_alt
def ideal_path(t, waypoint_list, wap1_row, wap2_row,begin_alt,begin_t):
    """
    三维线性插值生成理想路径
    :param t: 时间戳
    :param waypoint_list: 数组，格式为[[t, lon, lat, alt], ...]
    :return: 理想坐标 (lon, lat, alt)
    """
    # 提取各维度数据
    point1 = waypoint_list[wap1_row]
    point2 = waypoint_list[wap2_row]


    t_values = np.array([float(point1[0]), float(point2[0])])  # 明确转换为float
    lon_values = np.array([float(point1[2]), float(point2[2])])
    lat_values = np.array([float(point1[1]), float(point2[1])])
    alt_values = np.array([float(point1[3]), float(point2[3])])
    # 为每个维度创建插值函数
    lon_interp = interp1d(
        t_values, lon_values,
        kind='linear',
        fill_value='extrapolate',
        bounds_error=False
    )
    lat_interp = interp1d(
        t_values, lat_values,
        kind='linear',
        fill_value='extrapolate',
        bounds_error=False
    )
    if float(point1[3]) < float(point2[3]):
        k = 25 / 3
    else: #float(point1[3]) >=  float(point2[3])
        k = -25 / 3

    t_start = begin_t
    alt_start = begin_alt
    alt_max = float(point2[3])
    t_transition = t_start + (alt_max - alt_start) / k
    t_points = [t_start, t_transition]
    alt_points = [alt_start, alt_max]
    # 生成插值函数
    alt_ref = interp1d(
        t_points, alt_points,
        kind='linear',
        fill_value=(alt_start, alt_max),  # 外推行为
        bounds_error=False
    )

    return (float(lon_interp(t)), float(lat_interp(t)), float(alt_ref(t)))
def haversine_distance(point1, point2):
    """caculate the curve between two point in the earth, it is necesasry to through this formular if distance is longer than 100km"""
    lat1, lon1 = radians(point1[0]), radians(point1[1])
    lat2, lon2 = radians(point2[0]), radians(point2[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return 6371 * 2 * atan2(sqrt(a), sqrt(1-a))  # 6371km The radius of the Earth
def distance_to_great_circle(point, waypoint1, waypoint2):
    """计算点到大圆航线（理想路径）的球面距离"""
    # 向量法求投影点（近似）
    lat, lon = radians(point[0]), radians(point[1])
    lat1, lon1 = radians(waypoint1[0]), radians(waypoint1[1])
    lat2, lon2 = radians(waypoint2[0]), radians(waypoint2[1])

    # 计算投影参数 t
    dx = lon2 - lon1
    dy = lat2 - lat1
    t = ((lon - lon1) * dx + (lat - lat1) * dy) / (dx ** 2 + dy ** 2 + 1e-10)
    t = np.clip(t, 0, 1)  # 限制在线段内
    proj_lon = lon1 + t * dx
    proj_lat = lat1 + t * dy

    # 计算点到投影点的距离
    proj_point = [degrees(proj_lat), degrees(proj_lon)]
    return haversine_distance(point, proj_point)
def calculate_flight_rmse(waypoint1, waypoint2, flight_df):
    """计算实际飞行路径与理想航线的 RMSE"""
    distances = []
    for _, row in flight_df.iterrows():
        actual_point = (row['Latitude'], row['Longitude'])
        dist = distance_to_great_circle(actual_point, waypoint1, waypoint2)
        distances.append(dist)

    rmse = np.sqrt(np.mean(np.array(distances) ** 2))
    return rmse
def waypoint_cor_capture(waypoints, row_num, la_lo_al = 3):
    data = waypoints[row_num]
    position = data[:la_lo_al]
    wap_name = name_converge(data[3],row_num)

    return position, wap_name
def check_landing_status(df_fligt, wp2_milliseconds, ID, action):
    """
    检查着陆状态（从主函数提取的独立逻辑）
    """
    df_flight_landing = df_fligt[df_fligt['Milliseconds'] > wp2_milliseconds]
    target_column = 'IsOnGround'
    window_size = 30

    if len(df_flight_landing) == 0:
        print(f"警告：着陆阶段数据为空，无法判断连续状态______{ID}_{action}")
        return 0
    elif df_flight_landing[target_column].isna().all():
        print(f"警告：目标列'{target_column}'全为NaN值，无法判断连续状态______{ID}_{action}")
        return 0
    elif len(df_flight_landing) < window_size:
        print(f"警告：着陆阶段数据不足{window_size}行，无法完成连续判断______{ID}_{action}")
        return 0
    else:
        try:
            has_consecutive = (
                    df_flight_landing[target_column]
                    .rolling(window=window_size)
                    .apply(lambda x: np.all(x == 1), raw=True)
                    .max() == 1
            )
            return 1 if has_consecutive else 0
        except Exception as e:
            print(f"连续状态判断出错: {str(e)}")
            return 0
def name_converge(wap_name, row_num):
    if row_num >= 8:
        row_num -=8
    #——————————
    if row_num == 0 or row_num ==1:
        row_num = row_num*6 +0.5
        wap_name = f'WP{row_num}'
    else:
        parts = re.split(r'[_\ ]', wap_name)
        wap_num =parts[-1]
        wap_name = f'WP{wap_num}'
    return wap_name


def get_standard_path_length(waypoint_list, wap1_row, wap2_row, km_per_segment=3):
    """
    计算两个航点之间标准路径的总长度（基于经纬度的大圆距离）

    Args:
        waypoint_list: 航点列表
        wap1_row: 起始航点索引
        wap2_row: 结束航点索引

    Returns:
        total_distance_km: 标准路径总长度（公里）
    """
    point1 = waypoint_list[wap1_row]
    point2 = waypoint_list[wap2_row]

    # 提取经纬度
    lat1 = float(point1[1])  # 注意：根据你的 waypoint_list 结构
    lon1 = float(point1[2])
    lat2 = float(point2[1])
    lon2 = float(point2[2])

    # 使用 haversine 计算大圆距离
    total_distance = haversine_distance((lat1, lon1), (lat2, lon2))
    if total_distance <= 0:
        print("警告：标准路径距离为0")
        return None

    base_segments = int(np.ceil(total_distance / km_per_segment))
    # 如果总距离正好是 km_per_segment 的整数倍
    if abs(total_distance % km_per_segment) < 1e-9:
        num_segments = base_segments
        middle_dist  = km_per_segment

    else:
        # 计算中间段应该多短
        # 总距离 = (N-1) * km_per_segment + middle_dist
        # 其中 N 是段数，middle_dist < km_per_segment

        # 尝试不同的段数，从 base_segments 开始
        for N in [base_segments, base_segments + 1]:
            if N < 1:
                continue
            # 中间段距离
            middle_dist = total_distance - (N - 1) * km_per_segment
            if 0 < middle_dist <= km_per_segment:
                num_segments = N
                break
        else:
            # 如果都不满足，使用最简单的方法
            num_segments = base_segments
            middle_dist = total_distance - (num_segments - 1) * km_per_segment
            if middle_dist <= 0:
                num_segments = base_segments + 1
                middle_dist = total_distance - (num_segments - 1) * km_per_segment
    # print(f"总距离 {total_distance:.2f}，段数 = {num_segments}，")
    segment_distances = []
    for i in range(num_segments):
        if i == num_segments // 2:
            segment_distances.append(middle_dist)
        else:
            segment_distances.append(km_per_segment)


    cut_values = np.linspace(-1, 1, num_segments)
    cut_values = np.round(cut_values, 2)

    # ========== 计算每个切割点的位置 ==========
    cut_distances = [0.0]
    cumulative = 0.0
    for i, dist in enumerate(segment_distances[:-1]):  # 不包括最后一段
        cumulative += dist
        cut_distances.append(cumulative)
    # 确保最后一点是总距离
    if len(cut_distances) < num_segments:
        cut_distances.append(total_distance)

    cut_points = []
    for i, dist in enumerate(cut_distances):
        ratio = dist / total_distance if total_distance > 0 else 0

        # 线性插值
        cut_lat = lat1 + (lat2 - lat1) * ratio
        cut_lon = lon1 + (lon2 - lon1) * ratio

        cut_points.append({
            'lat': cut_lat,
            'lon': cut_lon,
            'cut_value': cut_values[i],
            'index': i
        })

    return {
        'total_distance': total_distance,
        'num_segments': num_segments,
        'cut_points': cut_points,
        'cut_values': cut_values.tolist()
    }

def cut_dataframe_by_distance(df_fligt, wp1_milliseconds, wp2_milliseconds,
                                    stage, wap1_row, wap2_row, waypoint_list):
    """
    切割航段数据并按时间窗口分配 cut_line 值

    Args:
        df_fligt: 完整飞行数据
        wp1_milliseconds: 起始航点时间戳
        wp2_milliseconds: 结束航点时间戳
        stage: 航段名称
        time_window: 时间窗口（秒），默认30秒

    Returns:
        df_cut: 带有 cut_line 列的数据框
    """
    try:
        # 获取行索引
        idx1 = df_fligt[df_fligt['Milliseconds'] == wp1_milliseconds].index[0]
        idx2 = df_fligt[df_fligt['Milliseconds'] == wp2_milliseconds].index[0]

        start, end = min(idx1, idx2), max(idx1, idx2)
        df_cut = df_fligt.iloc[start:end + 1].copy()
        df_cut = df_cut.reset_index(drop=True)

        cut_points_info = get_standard_path_length(waypoint_list, wap1_row, wap2_row, km_per_segment=1)

        cut_points = cut_points_info['cut_points']
        num_segments = cut_points_info['num_segments']
        cut_values = cut_points_info['cut_values']

        df_cut['cut_line'] = 0.0
        cut_indices = []  # 存储每个切割点对应的数据行索引

        for i, cut_point in enumerate(cut_points):
            target_lat = cut_point['lat']
            target_lon = cut_point['lon']
            cut_value = cut_point['cut_value']

            # 计算每个数据点到目标切割点的距离
            distances = []
            for idx, row in df_cut.iterrows():
                dist = haversine_distance(
                    (row['Latitude'], row['Longitude']),
                    (target_lat, target_lon)
                )
                distances.append((idx, dist))

            # 找到最近的数据点
            closest_idx = min(distances, key=lambda x: x[1])[0]
            cut_indices.append(closest_idx)

            # 标记该点为切割点
            df_cut.loc[closest_idx, 'is_cut_point'] = True
            df_cut.loc[closest_idx, 'cut_point_index'] = i
            df_cut.loc[closest_idx, 'target_cut_value'] = cut_value
            df_cut.loc[closest_idx, 'cut_distance_km'] = distances[closest_idx][1]

        # ========== 分配 cut_line 值 ==========
        # 方法：两个切割点之间的所有行属于前一个切割点的段
        for i in range(len(cut_indices)):
            if i < len(cut_indices) - 1:
                # 当前切割点到下一个切割点之间的行
                start_idx = cut_indices[i]
                end_idx = cut_indices[i + 1]

                # 确保 start_idx <= end_idx
                if start_idx <= end_idx:
                    df_cut.loc[start_idx:end_idx, 'cut_line'] = float(cut_values[i])
                else:
                    df_cut.loc[end_idx:start_idx, 'cut_line'] = float(cut_values[i])
            else:
                # 最后一个切割点到数据结束
                start_idx = cut_indices[i]
                df_cut.loc[start_idx:, 'cut_line'] = float(cut_values[i])

        # 确保第一个切割点之前的数据属于第一个段
        first_cut_idx = cut_indices[0]
        df_cut.loc[:first_cut_idx, 'cut_line'] = float(cut_values[0])

        # ========== 添加元数据 ==========
        df_cut['segment_idx'] = -1
        df_cut['segment_total'] = num_segments
        for i, val in enumerate(cut_values):
            mask = df_cut['cut_line'] == val
            df_cut.loc[mask, 'segment_idx'] = i

        # 记录切割信息
        df_cut['standard_path_length'] = cut_points_info['total_distance']
        df_cut['num_segments'] = num_segments

        # 打印调试信息
        # print(f"  切割点索引: {cut_indices}")
        # print(f"  cut_line 分布: {df_cut['cut_line'].value_counts().sort_index().to_dict()}")

        return df_cut

    except IndexError as e:
        print(f"错误：未找到 {stage} 中的航点数据 - {e}")
        return None

def butter_lowpass(data, cutoff, fs, order=4):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    return filtfilt(b, a, data)
def butter_highpass(data, cutoff, fs, order=4):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='high', analog=False)
    return filtfilt(b, a, data)
def jerk_intergration (df_full_segment, df_sub_segment=None):
    time = df_full_segment['Milliseconds'].values  # 确保是 numpy 数组
    height = df_full_segment['Altitude'].values

    # 检查数据有效性
    if len(time) < 4:
        # print("警告：数据点不足，无法计算 jerk")
        return 777778.0, 777778.0, 777778.0
    velocity = np.diff(height) / np.diff(time)

    if np.any(np.diff(time) == 0):
        print("---------------------------------存在重复时间点！")

    if np.any(np.isnan(time)) or np.any(np.isinf(time)):
        print("----------------------------------时间数据包含 NaN/Inf！")

    time_vel = (time[:-1] + time[1:]) / 2  # 速度对应的时间中点

    # 计算加速度（二阶中心差分）
    dt_acc = (time[2:] - time[:-2]) / 2
    diff_v = np.diff(velocity)

    acceleration = diff_v / dt_acc  # 长度 N-2
    time_acc = (time_vel[:-1] + time_vel[1:]) / 2  # 加速度对应

    fs = 100  # 采样频率 (Hz)
    cutoff = 5  # 截止频率 (Hz)，根据信号调整
    acceleration_highpass = butter_highpass(acceleration, cutoff=1, fs=100)  # 导致急动度失真
    acceleration_low_pass = butter_lowpass(acceleration, cutoff, fs)

    # ========== 计算三种 jerk ==========

    if len(df_sub_segment) <= 4:
        #分断后数据点不够
        return 777779.0, 777779.0, 777779.0
    else:
        # 1. 高通滤波后的 jerk
        jerk_hp = np.diff(acceleration_highpass) / np.diff(time_acc)
        time_jerk_hp = (time_acc[:-1] + time_acc[1:]) / 2

        # 2. 无滤波 jerk
        jerk_no_filter = np.diff(acceleration) / np.diff(time_acc)
        time_jerk_no_filter = (time_acc[:-1] + time_acc[1:]) / 2

        # 3. 低通滤波后的 jerk
        jerk_lp = np.diff(acceleration_low_pass) / np.diff(time_acc)
        time_jerk_lp = (time_acc[:-1] + time_acc[1:]) / 2

        # ========== 第三步：截取子段对应的 jerk 值并积分 ==========
        sub_start_time = df_sub_segment['Milliseconds'].iloc[0]
        sub_end_time = df_sub_segment['Milliseconds'].iloc[-1]

        # 截取三种 jerk 序列中对应时间范围的部分
        def extract_jerk_for_sub(jerk_array, time_array, start_t, end_t):
            """截取指定时间范围内的 jerk 值"""
            mask = (time_array >= start_t) & (time_array <= end_t)
            return jerk_array[mask], time_array[mask]

        # 截取高通滤波 jerk
        jerk_hp_sub, time_hp_sub = extract_jerk_for_sub(jerk_hp, time_jerk_hp, sub_start_time, sub_end_time)
        # 截取无滤波 jerk
        jerk_no_sub, time_no_sub = extract_jerk_for_sub(jerk_no_filter, time_jerk_no_filter, sub_start_time, sub_end_time)
        # 截取低通滤波 jerk
        jerk_lp_sub, time_lp_sub = extract_jerk_for_sub(jerk_lp, time_jerk_lp, sub_start_time, sub_end_time)

        def integrate_jerk_sub(jerk_sub, time_sub):
            """对子段的 jerk 进行积分并除以时间"""
            if len(jerk_sub) < 2:
                return 0.0

            jerk_abs = np.abs(jerk_sub)
            dt = np.diff(time_sub)

            if len(dt) == 0:
                return 0.0

            # 梯形积分
            integral = 0.5 * np.sum(dt * (jerk_abs[1:] + jerk_abs[:-1]))

            # 除以子段时间（归一化到每秒） #！！这个部分看之后要不要删除，因为原本的逻辑是没有归一化的
            duration = time_sub[-1] - time_sub[0]
            if duration > 0:
                return integral / duration
            else:
                return integral

        jerk_hp_normalized = integrate_jerk_sub(jerk_hp_sub, time_hp_sub)
        jerk_no_normalized = integrate_jerk_sub(jerk_no_sub, time_no_sub)
        jerk_lp_normalized = integrate_jerk_sub(jerk_lp_sub, time_lp_sub)

        return jerk_no_normalized, jerk_hp_normalized, jerk_lp_normalized
def intergration_mian(df_fligt, wp_df_list, waypoints, ft_csv_path):
    dimension_num = 2
    df_all = pd.DataFrame(columns=['ID', 'condition', 'action', 'stage', 'cut_line','path_rmse','land_s_n', 'jerk', 'jerk_HP', 'jerk_LP'])
    parts = re.split(r'[_/.\\]', ft_csv_path)
    ID = parts[-5]  # Extract ID
    condition = parts[-4]
    action = parts[-2]
    wp_match_list = {8: 2  # wp0.5: wp1
        , 2: 3  # wp1: wp2
        , 3: 4  # wp2: wp3
        , 4: 5  # wp3: wp4
        , 5: 6  # wp4: wp5

        , 6: 7  # wp5: wp6
        , 7: 9  # wp6: wp6.5
                     }
    milliseconds = wp_df_list['Milliseconds'].values
    milliseconds = np.insert(milliseconds, 0, [0, 0])
    waypoint_array = np.array([
        [lat, lon, alt, name] for lat, lon, alt, name in waypoints
    ])

    if len(milliseconds) == len(waypoint_array):
        waypoint_list = np.column_stack([milliseconds, waypoint_array])
    else:
        raise ValueError("时间数据与航路点数量不匹配！")

    stop_signal_777 = 'False'

    for wap1_row, wap2_row in wp_match_list.items():
        wap1, wap1_name = waypoint_cor_capture(waypoints, row_num=wap1_row, la_lo_al=dimension_num)
        wap2, wap2_name = waypoint_cor_capture(waypoints, row_num=wap2_row, la_lo_al=dimension_num)

        wp1_milliseconds = wp_df_list.loc[wp_df_list['WP'] == f"{wap1_name}", 'Milliseconds'].values[0]
        wp2_milliseconds = wp_df_list.loc[wp_df_list['WP'] == f"{wap2_name}", 'Milliseconds'].values[0]

        stage = f"{wap1_name}_{wap2_name}"

        if stop_signal_777 == 'False':
            # ========== 获取带分段信息的航段数据 ==========

            df_fligt_dut = cut_dataframe_by_distance(df_fligt, wp1_milliseconds, wp2_milliseconds, stage,wap1_row, wap2_row,waypoint_list)

            if df_fligt_dut is None or len(df_fligt_dut) == 0:
                print(f"警告：{stage} 数据为空，跳过")
                continue

            # ========== 按 cut_line 分组处理 ==========
            cut_lines = sorted(df_fligt_dut['cut_line'].unique())

            for cut_val in cut_lines:
                # 提取当前分段的子数据
                df_sub = df_fligt_dut[df_fligt_dut['cut_line'] == cut_val].copy()

                if len(df_sub) < 3:
                    print(f"警告：{stage} cut_line={cut_val} 数据点不足2个，跳过")
                    continue

                # ========== 计算各指标 ==========
                normalize_deviation, deviation_alt = calculate_segment_deviation_normalize(df_sub, waypoint_list, wap1_row, wap2_row)

                # 检查异常值
                if normalize_deviation == 888.0 or deviation_alt == 888.0:
                    print(f"{ID}_{action}_{stage}_cut{cut_val}: 过多异常数据")

                if normalize_deviation == 777.0 or deviation_alt == 777.0:
                    stop_signal_777 = 'TRUE'
                    jerk_no_filter = jerk_hp = jerk_lp = 77777.0
                    rmse = 777.0
                    normalize_deviation = 777.0
                    deviation_alt = 777.0
                    landing_judgement = 0
                else:
                    # 正常计算
                    if len(df_fligt_dut) >= 16:
                        jerk_no_filter, jerk_hp, jerk_lp = jerk_intergration(df_fligt_dut, df_sub)
                    else:
                        jerk_no_filter = jerk_hp = jerk_lp = 77777.0

                    rmse = calculate_flight_rmse(wap1, wap2, df_sub)
                    landing_judgement = wp_df_list.loc[wp_df_list['WP'] == f"{wap2_name}", 'land_s_n'].values[0]

                    # 特殊处理：WP6_WP6.5 段的着陆判断
                    if wap2_name == 'WP6.5':
                        landing_judgement = check_landing_status(df_fligt, wp2_milliseconds, ID, action)
                # print("stage: ",stage, "cut_val: ", cut_val)
                # ========== 输出一行数据（包含 cut_line） ==========
                new_row = pd.DataFrame([{
                    'ID': ID,
                    'condition': condition,
                    'action': action,
                    'stage': stage,
                    'cut_line': cut_val,  # 新增：分段标识
                    'path_rmse': rmse,
                    'normalize_deviation': normalize_deviation,
                    'alt_deviation': deviation_alt,
                    'land_s_n': landing_judgement,
                    'jerk': jerk_no_filter,
                    'jerk_HP': jerk_hp,
                    'jerk_LP': jerk_lp
                }])
                df_all = pd.concat([df_all, new_row], ignore_index=True)

        else:
            # ========== 异常情况：为每个分段生成异常记录 ==========
            cut_lines = df_fligt_dut['cut_line'].unique() if 'df_fligt_dut' in locals() else [-1]
            for cut_val in cut_lines:
                new_row = pd.DataFrame([{
                    'ID': ID,
                    'condition': condition,
                    'action': action,
                    'stage': stage,
                    'cut_line': cut_val,
                    'path_rmse': 777.0,
                    'normalize_deviation': 777.0,
                    'alt_deviation': 777.0,
                    'land_s_n': 0,
                    'jerk': 777.0,
                    'jerk_HP': 777.0,
                    'jerk_LP': 777.0
                }])
                df_all = pd.concat([df_all, new_row], ignore_index=True)

        # 后处理：处理 WP6_WP6.5 段的 land_s_n
    if 'path_rmse' in df_all.columns and df_all["path_rmse"].isna().any():
        df_all.loc[df_all["stage"] == "WP6_WP6.5", "land_s_n"] = 0

    return df_all
