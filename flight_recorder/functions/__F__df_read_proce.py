import pandas as pd
import numpy as np
import datetime


def simulator_time_to_utc(timestamp, type):
    if type == 'AbsoluteTime':
        epoch_2000 = datetime.datetime(2000, 1, 1, tzinfo=datetime.timezone.utc)
        return epoch_2000 + datetime.timedelta(seconds=timestamp)
    if type == 'Milliseconds':
        milliseconds = timestamp / 1000  # 转换为秒
        milliseconds = milliseconds - milliseconds.iloc[0]
        return milliseconds

def calculate_vertical_velocity(group):
    delta_ms = group['Milliseconds'].iloc[-1] - group['Milliseconds'].iloc[0]
    delta_alt = group['Altitude'].iloc[-1] - group['Altitude'].iloc[0]
    return delta_alt / delta_ms if delta_ms != 0 else np.nan  # 避免除零错误

def read_process (FT_path_csv):
    df_fligt_original = pd.read_csv(FT_path_csv)
    time_diff = np.diff(df_fligt_original['Milliseconds'])
    zero_diff_indices = np.where(time_diff == 0)[0] + 1  # 找到差值为0的位置（+1是因为diff结果比原数据少1个）

    if len(zero_diff_indices) > 0:
        # print(f"警告：发现 {len(zero_diff_indices)} 处时间差为零，正在删除对应行...")
        df_fligt_original = df_fligt_original.drop(zero_diff_indices).reset_index(drop=True)
    # print(f"原始数据形状: {df_fligt.shape}")
    n_compreses = 10  # 每 30 行压缩为 1 行

    remainder = len(df_fligt_original) % n_compreses
    if remainder != 0:
        df_fligt_original = df_fligt_original.iloc[:-(len(df_fligt_original) % n_compreses)]
    # print(df_fligt)
    milliseconds = df_fligt_original['Milliseconds'].copy()
    seconds = simulator_time_to_utc (milliseconds, type = 'Milliseconds')
    df_fligt_original['Milliseconds'] = seconds
    return df_fligt_original

if __name__ == '__main__':
    FT_path_csv=r"C:\Users\26060\OneDrive\Desktop\after_logger_raw\N00\perfect.csv"
    df = read_process (FT_path_csv)
    print(df)

    pd.set_option('display.max_rows', None)
    print(df['VerticalVelocity'])