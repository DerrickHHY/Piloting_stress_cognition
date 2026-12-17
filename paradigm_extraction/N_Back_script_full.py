import pandas as pd
import numpy as np
from variables import input_directories
import os
import re
def NBack_reading (csv_NBACK_path):
    desired_columns = [ 'NO',
                        'key_resp_v.rt', 'correct_visual','key_resp_v.keys',
                       'trial-state_visual', 'trial-state_adudio',
                        'oral_resp_a.rt', 'oral_resp_a.keys', 'corr_respond_a']
    data_NBACK = pd.read_csv(csv_NBACK_path)
    data_NBACK = data_NBACK[desired_columns]
    data_NBACK = data_NBACK.dropna(subset=['trial-state_visual'])
    data_NBACK['key_resp_v.keys'] = data_NBACK['key_resp_v.keys'].fillna('NO_RESPOND')
    data_NBACK.loc[data_NBACK['key_resp_v.keys'] == 'NO_RESPOND', 'correct_visual'] = 999
    data_NBACK.loc[data_NBACK['key_resp_v.rt'] < 0.7, 'correct_visual'] = 999
    data_NBACK['oral_resp_a.keys'] = data_NBACK['oral_resp_a.keys'].replace({
                'UNKNOWN': 'NO_RESPOND',
                'YES': 'l',
                'NO': 'a'
            })
    data_NBACK['correct_audio'] = 0  # 默认值
    data_NBACK.loc[data_NBACK['oral_resp_a.keys'] == 'NO_RESPOND', 'correct_audio'] = 999
    data_NBACK.loc[data_NBACK['oral_resp_a.keys'] == data_NBACK['corr_respond_a'], 'correct_audio'] = 1
    data_NBACK.loc[data_NBACK['oral_resp_a.rt'] < 0.7, 'correct_audio'] = 999
    # 先转换正确答案
    # 然后还需要根据key_resp_v.keys是否有空值来转换 correct_visual中的值把0转化为999, 赋予整个999的意义就是missing respond
    # 还需要根据rt来删去一部分正确答案
#pd.set_option('display.max_rows', None)  # Set to None to display all rows
    conditions = [
            (data_NBACK['trial-state_adudio'] == 'Audio OUT!') & (data_NBACK['trial-state_visual'] != 'Visaul OUT!'),
            (data_NBACK['trial-state_adudio'] != 'Audio OUT!') & (data_NBACK['trial-state_visual'] == 'Visaul OUT!'),
            (data_NBACK['trial-state_adudio'] != 'Audio OUT!') & (data_NBACK['trial-state_visual'] != 'Visaul OUT!')
        ]
    codes = [
        'visual_block',  # R1, cs
        'audio_block',  # R1, cc
        'dual_block'
    ]
    data_NBACK['action_condition_code'] = np.select(conditions, codes, default='other')

    def Nback_block_order(target_block):
        count = 0
        for index in data_NBACK.index:
            if data_NBACK.at[index, 'action_condition_code'] == target_block:
                if count < 42:
                    data_NBACK.at[index, 'action_condition_code'] = f'{target_block}_1'
                    count += 1
                else:
                    if count < 84:
                        data_NBACK.at[index, 'action_condition_code'] = f'{target_block}_2'
                        count += 1
                    else:
                        if count < 126:
                            data_NBACK.at[index, 'action_condition_code'] = f'{target_block}_3'
                            count += 1
                        else:
                            if count < 168:
                                data_NBACK.at[index, 'action_condition_code'] = f'{target_block}_4'
                                count += 1
                            else:
                                break

    block_list = ['dual_block', 'visual_block', 'audio_block']
    for block_name in block_list:
        target_block = block_name
        Nback_block_order(target_block)
    # data_NBACK.index = range(len(data_NBACK))
    data_NBACK = data_NBACK.reset_index(drop=True)
    return data_NBACK
#----------------
def Nback_accuracy_calculate (data_set):


    filtered_data = data_set[(data_set['trial-state_adudio'] != 'control') & (data_set['trial-state_visual'] != 'control')]
    data_set_clean_v, missing_resp_num_v, data_set_clean_a, missing_resp_num_a = Nback_reactime_filting(filtered_data)

    if len(data_set_clean_v) > 0:  # Check if the filtered DataFrame is not empty
        correct_count_v = (filtered_data['correct_visual'] == 1).sum()
        accuracy_v = correct_count_v /40
    else:
        accuracy_v = 0  # Set accuracy to 0 if no matching rows

    if len(data_set_clean_a) > 0:  # Check if the filtered DataFrame is not empty
        correct_count_a = (filtered_data['correct_audio'] == 1).sum()
        accuracy_a = correct_count_a /40
    else:
        accuracy_a = 0  # Set accuracy to 0 if no matching rows

    return accuracy_v, accuracy_a

def Nback_reactime_filting(data_set):
    """
    过滤掉correct_visual为999的行
    参数:
        data_set: 待处理数据集
        data_select: 需要保留的RT列名
    返回:
        data_set_clean: 过滤后的数据
        data_select: 传递的列名
        missing_resp_num: 被过滤的行数
    """
    # 筛选出correct_visual不等于999的行
    # desired_columns = [ 'NO',
    #                     'key_resp_v.rt', 'correct_visual','key_resp_v.keys',
    #                    'trial-state_visual', 'trial-state_adudio',
    #                     'oral_resp_a.rt', 'oral_resp_a.keys', 'corr_respond_a']
    #                     #之后会再加一列新的'correct_audio'对标correct_visual
    #                     #还有action_condition_code，标识状态
    desired_col_visual = ['NO', 'trial-state_visual', 'key_resp_v.rt', 'correct_visual', 'action_condition_code']
    desired_col_audio = ['NO', 'trial-state_adudio', 'oral_resp_a.rt', 'correct_audio', 'action_condition_code']
    data_NBACK_v = data_set[desired_col_visual]
    data_set_clean_v = data_NBACK_v[data_NBACK_v['correct_visual'] != 999]
    missing_resp_num_v = len(data_NBACK_v) - len(data_set_clean_v)

    data_NBACK_a = data_set[desired_col_audio]
    data_set_clean_a = data_NBACK_a[data_NBACK_a['correct_audio'] != 999]
    missing_resp_num_a = len(data_NBACK_a) - len(data_set_clean_a)

    return data_set_clean_v, missing_resp_num_v,  data_set_clean_a, missing_resp_num_a
def Nback_reactime_calculate (data_set):
    filtered_data = data_set[
                        (data_set['trial-state_adudio'] != 'control') &
                        (data_set['trial-state_visual'] != 'control')]

    data_set_clean_v, missing_resp_num_v, data_set_clean_a, missing_resp_num_a = Nback_reactime_filting(filtered_data)
    valid_min, valid_max = 0.69, 2.51
    # print("-------------V RT-------------")
    mask_v = (data_set_clean_v['key_resp_v.rt'] >= valid_min) & (data_set_clean_v['key_resp_v.rt'] <= valid_max)
    valid_rt_v = data_set_clean_v.loc[mask_v, 'key_resp_v.rt']
    if len(valid_rt_v) > 0:
        rt_v = valid_rt_v.mean()
    else:
        rt_v = 0

    # print("-------------A RT-------------")
    mask_a = (data_set_clean_a['oral_resp_a.rt'] >= valid_min) & (data_set_clean_a['oral_resp_a.rt'] <= valid_max)
    valid_rt_a = data_set_clean_a.loc[mask_a, 'oral_resp_a.rt']
    if len(valid_rt_a) > 0:
        rt_a = valid_rt_a.mean()
    else:
        rt_a = 0

    return rt_v, rt_a, missing_resp_num_v, missing_resp_num_a

def Nback_main(filename, input_directory, target_blocks_N, df_list):
    # path= r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\N6\CC\N6_CC_P_NB_FULL.csv"
    print(filename)
    parts = re.split(r'[_\.]', filename)

    ID = parts[-6]
    condition = parts[-5]
    csv_NBACK_path = f"{input_directory}/{filename}"
    data_NBACK = NBack_reading(csv_NBACK_path)

    for i, target_block in enumerate(target_blocks_N):

        sta_row = i * 42
        end_row = (i + 1) * 42 - 1
        selected_df_original = data_NBACK.loc[sta_row:end_row] # only with 42 row for each conditions
        desired_cols = ['key_resp_v.rt', 'correct_visual', 'oral_resp_a.rt', 'correct_audio']
        selected_df = selected_df_original[desired_cols]
        # print (f"{target_block}-----------------------------------------------------------{i}---------------")
        # print (selected_df)
        # print(selected_df.columns.tolist())
        rn_column_mapping = {
            'correct_visual': 'Corr_V',
            'key_resp_v.rt': 'RT_V',
            'oral_resp_a.rt': 'RT_A',
            'correct_audio': 'Corr_A',
            # ... 继续添加其他列
        }
        selected_df = selected_df.rename(columns=rn_column_mapping)
        selected_df['trail_num'] = selected_df.reset_index().index + 1
        selected_df["ID"] = ID
        selected_df["condition"] = condition
        selected_df["action"] = target_block
        # v_accuracy, a_accuracy = Nback_accuracy_calculate(selected_df_original)
        rt_v, rt_a, missing_resp_num_v, missing_resp_num_a = Nback_reactime_calculate(selected_df_original)
        selected_df["missing_v"] = missing_resp_num_v
        selected_df["missing_a"] = missing_resp_num_a

        df_list.append(selected_df)


if __name__ == "__main__":
    # back_file_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\N6\CC\N6_CC_P_NB_FULL.csv"
    # df_list = []
    # input_directory = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\N6\CC"
    # filename = 'N6_CC_P_NB_FULL.csv'
    # #"C:\Users\26060\OneDrive\Desktop\data_flight\Data\N6\CC\N6_CC_P_NB_FULL.csv"
    # Nback_main (filename, input_directory, target_blocks_N, df_list)
    # print (df_list)

    csv_file_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\data_extraction\primary_data"
    saving_name = "Nback_full_full"
    # input_directories=['C:/Users/26060/OneDrive/Desktop/data_flight/Data/N5/CS']
    target_blocks_N = ['visual_block_1',
                       'visual_block_2',
                       'audio_block_1',
                       'audio_block_2',
                       'dual_block_1',
                       'dual_block_2',
                       'dual_block_3',
                       'dual_block_4']
    df_list = []
    paradigm_file_type = '_P_NB_FULL.csv'
    for input_directory in input_directories:
        if os.path.exists(input_directory):
            for filename in os.listdir(input_directory):
                if filename.endswith(paradigm_file_type):
                    Nback_main(filename, input_directory, target_blocks_N, df_list)

    csv_file_path_sec = f"{csv_file_path}\\{saving_name}.csv"
    df_list = pd.concat(df_list, ignore_index=True)
    df_list.to_csv(csv_file_path_sec, index=False)