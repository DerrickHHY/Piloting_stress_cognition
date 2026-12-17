import numpy as np
import pandas as pd
import re
def verify_milliseconds_match(wp_list, flight_df):
    """
    验证 wp_list 中的每个 Milliseconds 在 flight_df 中都有唯一对应的行

    参数:
        wp_list: 包含 WP 和 Milliseconds 的列表或DataFrame
        flight_df: 要检查的飞行数据DataFrame

    返回:
        tuple: (所有时间点是否都匹配, 不匹配的时间点列表)
    """
    # 确保 wp_list 是 DataFrame 格式
    if isinstance(wp_list, list):
        wp_df = pd.DataFrame(wp_list)
    else:
        wp_df = wp_list.copy()

    # 检查必需的列是否存在
    if 'Milliseconds' not in wp_df.columns or 'Milliseconds' not in flight_df.columns:
        raise ValueError("DataFrame 中必须包含 Milliseconds 列")

    # 找出不匹配的时间点
    missing_times = []
    duplicate_times = []

    for ms in wp_df['Milliseconds']:
        # 查找匹配的行数
        matches = flight_df[flight_df['Milliseconds'] == ms]

        if len(matches) == 0:
            missing_times.append(ms)
        elif len(matches) > 1:
            duplicate_times.append(ms)

    # 准备结果
    all_match = len(missing_times) == 0 and len(duplicate_times) == 0
    mismatch_info = {
        'missing': missing_times,
        'duplicate': duplicate_times
    }
    # print("所有时间点在飞行数据中都有唯一匹配")
    if not all_match:
        if mismatch_info['missing']:
            print(f"以下时间点在飞行数据中缺失: {mismatch_info['missing']}")
        if mismatch_info['duplicate']:
            print(f"以下时间点在飞行数据中有重复: {mismatch_info['duplicate']}")
def waypoint_cor_capture(waypoints, row_num = 0, la_lo_al = 3):
    data = waypoints[row_num]
    position = data[:la_lo_al]
    return position
def euclidean_distance(row, target):
    return np.sqrt((row['Latitude'] - target[0]) ** 2 + (row['Longitude'] - target[1]) ** 2)
def df_flight_clening (df_fligt,wp_df_list, waypoints,ft_csv_path):
    FILTER_POINT_WP1_milliseconds = wp_df_list.loc[wp_df_list['WP'] == 'WP1', 'Milliseconds'].values[0]
    df_original = df_fligt
    filtered_df = df_fligt[df_fligt['Milliseconds'] < FILTER_POINT_WP1_milliseconds]
    on_ground_df = filtered_df[filtered_df['IsOnGround'] == 1]
    parts = re.split(r'[_/.\\]', ft_csv_path)
    ID = parts[-5]  # Extract ID
    action = parts[-2]
    if not on_ground_df.empty:
        first_value = on_ground_df['Milliseconds'].iloc[-1]
        take_off = 1
    else:
        first_value = filtered_df['Milliseconds'].iloc[0]
        take_off = 0
        print(f"ERROT: No rows' IsOnGround is 1 before WP1_________{ID}_{action}")
    # df_fligt = df_fligt[df_fligt['Milliseconds'] > first_value-2]

    FILTER_POINT_WP6_milliseconds = wp_df_list.loc[wp_df_list['WP'] == 'WP6', 'Milliseconds'].values[0]
    filtered_df_last = df_fligt[df_fligt['Milliseconds'] > FILTER_POINT_WP6_milliseconds]
    ladning_df = filtered_df_last[filtered_df_last['IsOnGround'] == 1]
    if not ladning_df.empty:
        last_value = ladning_df['Milliseconds'].iloc[0]
        landing = 1
    else:
        if len(filtered_df_last) != 0:
            last_value = filtered_df_last['Milliseconds'].iloc[-1]
        else:
            last_value = FILTER_POINT_WP6_milliseconds
        landing = 0
        print(f"ERROT: No rows' IsOnGround is 1 after WP6_________{ID}_{action}")
    # df_fligt = df_fligt[df_fligt['Milliseconds'] < last_value+10]

    # df_fligt['Milliseconds'] = df_fligt['Milliseconds'] - first_value  # Subtract from all rows
    df_1 = {
        'WP': 'WP0.5',
        # 'latitude_diff': None,
        # 'longitude_diff': None,
        # 'altitude_diff_(m)': None,
        # 'overall_diff_(m)': None,
        'Milliseconds': first_value,
        'land_s_n': take_off
    }

    df_2 = {
        'WP': 'WP6.5',
        # 'latitude_diff': None,
        # 'longitude_diff': None,
        # 'altitude_diff_(m)': None,
        # 'overall_diff_(m)': None,
        'Milliseconds': last_value,
        'land_s_n': landing
    }
    df_1 = pd.DataFrame([df_1])
    df_2 = pd.DataFrame([df_2])
    wp_df_list = pd.concat([wp_df_list, df_1], ignore_index=True)
    wp_df_list = pd.concat([wp_df_list, df_2], ignore_index=True)
    # wp_df_list['Milliseconds'] = wp_df_list['Milliseconds']- first_value

    extracted_1 = df_original[df_original['Milliseconds'] == first_value]
    extracted_2 = df_original[df_original['Milliseconds'] == last_value]
    df_1_waypoints = [float(extracted_1['Latitude'].values[0]), float(extracted_1['Longitude'].values[0]), float(extracted_1['Altitude'].values[0]), 'WP0.5']
    df_2_waypoints = [float(extracted_2['Latitude'].values[0]), float(extracted_2['Longitude'].values[0]), float(extracted_2['Altitude'].values[0]), 'WP6.5']
    waypoints.append(df_1_waypoints)
    waypoints.append(df_2_waypoints)
    return df_fligt, wp_df_list, waypoints
def capruring_cloeset_point_mian (waypoints, target_wps, df_fligt, wp_df_list, threthold,ft_csv_path, type = 'no'):
    for i, name_wp in enumerate(target_wps):
        i = i + 2
        target_la = waypoint_cor_capture(waypoints, row_num=i - 1, la_lo_al=3)
        # Capture the firsy 3 col to get the coorinated of way points
        target_wp = waypoint_cor_capture(waypoints, row_num=i, la_lo_al=3)


        lat_min = target_wp[0] - threthold
        lat_max = target_wp[0] + threthold
        lon_min = target_wp[1] - threthold
        lon_max = target_wp[1] + threthold

        filtered_df = df_fligt[(df_fligt['Longitude'] >= lon_min) & (df_fligt['Longitude'] <= lon_max)]
        filtered_df = filtered_df[(filtered_df['Latitude'] >= lat_min) & (filtered_df['Latitude'] <= lat_max)]

        if type == 'tesing':
            df_fligt['Distance'] = df_fligt.apply(lambda row: euclidean_distance(row, target=target_wp), axis=1)
            closest_aircraft = df_fligt.loc[df_fligt['Distance'].idxmin()]
            Milliseconds = closest_aircraft['Milliseconds']
            WP_judgemnet = 0.5
        else:
            if filtered_df.empty:
                # 处理空DataFrame的情况
                df_fligt['Distance'] = df_fligt.apply(lambda row: euclidean_distance(row, target=target_wp), axis=1)
                closest_aircraft = df_fligt.loc[df_fligt['Distance'].idxmin()]
                WP_judgemnet = 0
            # elif 'Distance' not in filtered_df.columns or filtered_df['Distance'].isna().all():
            #     # 处理没有Distance列或全为NA的情况
            #     filtered_df['Distance'] = filtered_df.apply(lambda row: euclidean_distance(row, target=target_wp), axis=1)
            #     closest_aircraft = filtered_df.loc[filtered_df['Distance'].idxmin()]
            #     WP_judgemnet = 0
            else:
                filtered_df['Distance'] = filtered_df.apply(lambda row: euclidean_distance(row, target=target_wp), axis=1)
                closest_aircraft = filtered_df.loc[filtered_df['Distance'].idxmin()]
                WP_judgemnet = 1


            # latitude_distance = abs(closest_aircraft['Latitude'] - target_wp[0])
            # longitude_distance = abs(closest_aircraft['Longitude'] - target_wp[1])
            # altitude_distance = abs(closest_aircraft['Altitude'] - target_wp[2]) * 0.3048
            # overall_diff = abs(total_distance(closest_aircraft, target_wp)) * 1000
            # VelocityBodyY = closest_aircraft['VelocityBodyY']
            Milliseconds = closest_aircraft['Milliseconds']
        df = {
            'WP': name_wp
            # , 'latitude_diff': latitude_distance
            # , 'longitude_diff': longitude_distance
            # , 'altitude_diff_(m)': altitude_distance
            # , 'overall_diff_(m)': overall_diff
            # , 'VelocityBodyY': VelocityBodyY
            , 'Milliseconds': Milliseconds,
            'land_s_n': WP_judgemnet
        }

        wp_df_list.append(df)
    wp_df_list = pd.DataFrame(wp_df_list)

    df_fligt, wp_df_list, waypoints = df_flight_clening(df_fligt, wp_df_list, waypoints,ft_csv_path)

    return df_fligt, wp_df_list, waypoints