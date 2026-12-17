import pandas as pd
import numpy as np
from variables import input_directories
import os
import re
csv_STR_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\N1\CC\N1_CC_P_STR.csv"


def Stroop_reading (csv_STR_path):
    desired_columns = ['condition', 'congruent', 'block', 'corr', 'resp.rt']
    # congrunet : 1 = congruent, 0 = incongruent
    data_Stroop = pd.read_csv(csv_STR_path)
    data_Stroop = data_Stroop[desired_columns]
    data_Stroop = data_Stroop.dropna()
    data_Stroop['resp.rt'] = data_Stroop['resp.rt'] * 1000
    #pd.set_option('display.max_rows', None)  # Set to None to display all rows


    # conditions = [
    #         (data_Stroop['trial-state_adudio'] == 'Audio OUT!') & (data_Stroop['trial-state_visual'] != 'Visaul OUT!'),
    #         (data_Stroop['trial-state_adudio'] != 'Audio OUT!') & (data_Stroop['trial-state_visual'] == 'Visaul OUT!'),
    #         (data_Stroop['trial-state_adudio'] != 'Audio OUT!') & (data_Stroop['trial-state_visual'] != 'Visaul OUT!')
    #     ]
    # codes = [
    #     'visual_block',  # R1, cs
    #     'audio_block',  # R1, cc
    #     'dual_block'
    # ]
    # data_Stroop['action_condition_code'] = np.select(conditions, codes, default='other')
    #
    # def Nback_block_order(target_block):
    #     count = 0
    #     for index in data_Stroop.index:
    #         if data_Stroop.at[index, 'action_condition_code'] == target_block:
    #             if count < 42:
    #                 data_Stroop.at[index, 'action_condition_code'] = f'{target_block}_1'
    #                 count += 1
    #             else:
    #                 if count < 84:
    #                     data_Stroop.at[index, 'action_condition_code'] = f'{target_block}_2'
    #                     count += 1
    #                 else:
    #                     if count < 126:
    #                         data_Stroop.at[index, 'action_condition_code'] = f'{target_block}_3'
    #                         count += 1
    #                     else:
    #                         if count < 168:
    #                             data_Stroop.at[index, 'action_condition_code'] = f'{target_block}_4'
    #                             count += 1
    #                         else:
    #                             break
    #
    # block_list = ['dual_block', 'visual_block', 'audio_block']
    # for block_name in block_list:
    #     target_block = block_name
    #     Nback_block_order(target_block)

    return data_Stroop
def Stroop_reactime_filting (data_set, data_select, missing_tyle = '[]'):

    data_set_clean = data_set[(data_set[f"{data_select}"] != missing_tyle)]
    missing_resp_num = len(data_set) - len(data_set_clean)
    return data_set_clean, data_select, missing_resp_num
def Stroop_reactime_calculate (data_set, target_block):
    data_select = "resp.rt"
    filtered_data = data_set[(data_set['block'] == target_block)]
    filtered_data, data_select,missing_resp_num_all = Stroop_reactime_filting(filtered_data, data_select, missing_tyle = '[]')
    # print("all")
    rt_all = filtered_data[f"{data_select}"]
    rt_all = [float(item) for item in rt_all]
    rt_all = [int(float(item)) for item in rt_all]
    if len(rt_all) > 0:
        rt_all = sum(rt_all) / len(rt_all)
    else:
        rt_all = 0

    filtered_data_con = data_set[(data_set['block'] == target_block) &
                               (data_set['congruent'] == 1)]
    filtered_data_con,data_select,missing_resp_num_con= Stroop_reactime_filting(filtered_data_con, data_select, missing_tyle='[]')
    rt_congruent = filtered_data_con[f"{data_select}"]
    rt_congruent = [float(item) for item in rt_congruent]
    rt_congruent = [int(float(item)) for item in rt_congruent]

    if len(rt_congruent) > 0:
        rt_congruent = sum(rt_congruent) / len(rt_congruent)
    else:
        rt_congruent = 0

    filtered_data_incon = data_set[(data_set['block'] == target_block) &
                               (data_set['congruent'] == 0)]
    filtered_data_incon,data_select,missing_resp_num_incon= Stroop_reactime_filting(filtered_data_incon, data_select, missing_tyle='[]')
    rt_incongruent = filtered_data_incon[f"{data_select}"]
    rt_incongruent = [float(item) for item in rt_incongruent]
    rt_incongruent = [int(float(item)) for item in rt_incongruent]

    if len(rt_incongruent) > 0:
        rt_incongruent = sum(rt_incongruent) / len(rt_incongruent)
    else:
        rt_incongruent = 0

    return rt_all, rt_congruent, rt_incongruent , missing_resp_num_all
def Stroop_accuracy_calculate (data_set,target_block):
    data_select = "corr"
    filtered_data = data_set[(data_set['block'] == target_block)]
    if len(filtered_data) > 0:  # Check if the filtered DataFrame is not empty
        accuracy = filtered_data[f"{data_select}"].mean()  # Mean of 1's gives the accuracy
    else:
        accuracy = 0  # Set accuracy to 0 if no matching rows

    filtered_data_con = data_set[(data_set['block'] == target_block) &
                               (data_set['congruent'] == 1)]
    if len(filtered_data_con) > 0:  # Check if the filtered DataFrame is not empty
        accuracy_con = filtered_data_con[f"{data_select}"].mean()  # Mean of 1's gives the accuracy
    else:
        accuracy_con = 0  # Set accuracy to 0 if no matching rows

    filtered_data_incon = data_set[(data_set['block'] == target_block) &
                               (data_set['congruent'] == 0 )]
    if len(filtered_data_incon) > 0:  # Check if the filtered DataFrame is not empty
        accuracy_incon = filtered_data_incon[f"{data_select}"].mean()  # Mean of 1's gives the accuracy
    else:
        accuracy_incon = 0  # Set accuracy to 0 if no matching rows

    return accuracy, accuracy_con, accuracy_incon
#_______________________________________
target_blocks_S = ["1", "2"]
df_list = []
def Stroop_main (filename, input_directory, target_blocks_S, df_list):
    parts = re.split(r'[_\.]', filename)  # Split the path by '/'
    # print (parts[-4])
    ID = parts[-5]  # Extract ID
    condition = parts[-4]  # Extract Condition
    csv_Stroop_path = f"{input_directory}/{filename}"
    data_Stroop = Stroop_reading(csv_Stroop_path)
    print(f"{filename}")
    for target_block in target_blocks_S:
        rt_all, rt_congruent, rt_incongruent, missing_resp_num_all = Stroop_reactime_calculate(data_Stroop, target_block)
        accuracy, accuracy_con, accuracy_incon = Stroop_accuracy_calculate (data_Stroop, target_block)
        df = {
            'ID': ID,
            'condition': condition,
            'action': f"Stroop_{target_block}",
            'ACC': accuracy,
            'ACC_congruent': accuracy_con,
            'ACC_incongruent': accuracy_incon,
            'RT': rt_all,
            'RT_congruent': rt_congruent,
            'RT_incongruent': rt_incongruent,
            'missing': missing_resp_num_all
        }
        df_list.append(df)
# Stroop_main ("N1_CC_P_STR.csv", "C:/Users/26060/OneDrive/Desktop/data_flight/Data/N1/CC", target_blocks_S, df_list)
# df_list = pd.DataFrame(df_list)
# print (df_list)

    # rt_all = filtered_data_tagert[f"{data_select}"]
    # rt_all = [float(item) for item in rt_all]
    # rt_all = [int(float(item)) for item in rt_all]

    # rt = sum(rt_all) / len(rt_all)
    # rt_all = filtered_data[f"{data_select}"].mean()
    #v_rt, v_rt_target, v_rt_nontagert, missing_resp_num_all= Nback_reactime_calculate(data_Stroop, target_block, vis_or_aud)
    #print (len(rt_all))#问题出在这里
    #print (f"{target_block}\nv_rt = {v_rt},v_rt_target {v_rt_target}, v_rt_nontagert {v_rt_nontagert},  missing_resp_num_all {missing_resp_num_all}")
