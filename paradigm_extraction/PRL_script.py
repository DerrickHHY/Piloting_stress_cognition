import pandas as pd
import numpy as np
from variables import input_directories
import os
import re
# csv_PRL_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\N1\CS\N1_CS_P_PRL.csv"
target_blocks_P = ['stable',
                   'reversal_1',
                   'reversal_2',
                   'reversal_3',
                   'reversal_4',
                   'reversal_5',
                   'OVERALL']
mapping_list_ss= {"stay_switch_two":2,
                "stay_switch_one":1}
mapping_list_wl= {"pre_wl_two":2,
                "pre_wl_one":1}
def stay_pers_PRL (data_set, new_c_name,  pre_line):
    #'stay_switch_two'
    data_set[f"{new_c_name}"] = 'control'
    data_set.loc[pre_line:, f"{new_c_name}"] = 1
    for i in range(pre_line, len(data_set)):
        if pre_line == 2:
            if (data_set.at[i, 'Response_reform'] == data_set.at[i - 1, 'Response_reform']
                    and data_set.at[i, 'Response_reform'] == data_set.at[i - 2, 'Response_reform']):
                data_set.at[i, f"{new_c_name}"] = 0  # preservation
            else:
                data_set.at[i, f"{new_c_name}"] = 1  # switch
        if pre_line == 1:
            if data_set.at[i, 'Response_reform'] == data_set.at[i - 1, 'Response_reform']:
                data_set.at[i, f"{new_c_name}"] = 0  # preservation
            else:
                data_set.at[i, f"{new_c_name}"] = 1  # switch
def pre_win_loss_PRL (data_set, new_c_name, pre_line):
    #'stay_switch_two'
    data_set[f"{new_c_name}"] = 'control'
    data_set.loc[pre_line:, f"{new_c_name}"] = 1
    for i in range(pre_line, len(data_set)):
        if pre_line == 2:
            value_1 = pd.to_numeric(data_set.at[i - 1, 'rewar_or_nothing'], errors='coerce')
            value_2 = pd.to_numeric(data_set.at[i - 2, 'rewar_or_nothing'], errors='coerce')
            value = value_1 + value_2
            data_set.at[i, f"{new_c_name}"] = value
            # print(f"value total = {value}")
            # print("_"* 100)
            # if value is -2, that is the consecutive loss
        if pre_line == 1:
            value_1 = pd.to_numeric(data_set.at[i - 1, 'rewar_or_nothing'], errors='coerce')
            # print(f"value 1= {value_1}")
            # print("_"*100)
            data_set.at[i, f"{new_c_name}"] = value_1
def PRL_reading (csv_PRL_path):
    desired_columns = ['Blocks',
                       'trials.thisIndex',
                       'High_Pro_Card',
                       'trial_response.keys',
                       'right_selection',
                       'rewar_or_nothing',
                       'cumulative_score',
                       'Response_reform']
    # congrunet : 1 = congruent, 0 = incongruent
    data_PRL = pd.read_csv(csv_PRL_path)
    data_PRL = data_PRL[desired_columns]
    data_PRL = data_PRL.dropna()
    data_PRL.reset_index(drop=True, inplace=True)
    #reset the order of df
    data_PRL['right_selection'] = data_PRL['right_selection']+1

    #pd.set_option('display.max_rows', None)  # Set to None to display all rows


    # conditions = [
    #         (data_PRL['trial-state_adudio'] == 'Audio OUT!') & (data_Stroop['trial-state_visual'] != 'Visaul OUT!'),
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
    return data_PRL
def PRL_reactime_filting (data_set, data_select, missing_tyle = '[]'):

    data_set_clean = data_set[(data_set[f"{data_select}"] != missing_tyle)]
    missing_resp_num = len(data_set) - len(data_set_clean)
    return data_set_clean, data_select, missing_resp_num
def PRL_accuracy_calculate (data_set,target_block):
    if target_block == 'OVERALL':
        data_select = "right_selection" # 0 = worng, 2 = right choose
        filtered_data_pre = data_set
        if len(filtered_data_pre) > 0:
            accuracy = filtered_data_pre[f"{data_select}"].mean() * 0.5  # Mean of 1's gives the accuracy
        else:
            accuracy = 0  # Set accuracy to 0 if no matching rows
    else:
        data_select = "right_selection" # 0 = worng, 2 = right choose
        filtered_data_pre = data_set[(data_set['Blocks'] == target_block)]
        if len(filtered_data_pre) > 0:
            accuracy = filtered_data_pre[f"{data_select}"].mean() * 0.5  # Mean of 1's gives the accuracy
        else:
            accuracy = 0  # Set accuracy to 0 if no matching rows

    return accuracy
def PRL_SWITCH_PERSERVA_calculate_block (data_set,target_block):
    data_select = "stay_switch_one"
    action = target_block
    filtered_data_all = data_set[(data_set['Blocks'] == target_block)]
    if len(filtered_data_all) > 0:
        p_switch_all = (filtered_data_all[f"{data_select}"] == 1).sum() / len(filtered_data_all) # 1 = switch
    else:
        p_switch_all = 'None'

    filtered_data_win = data_set[(data_set['Blocks'] == target_block)&
                                 (data_set['pre_wl_one'] == 1)]
    if len(filtered_data_win) > 0:
        p_switch_win = (filtered_data_win[f"{data_select}"] == 1).sum() / len(filtered_data_win) # 1 = switch
    else:
        p_switch_win = 'None'

    filtered_data_los = data_set[(data_set['Blocks'] == target_block) &
                                     (data_set['pre_wl_one'] == -1)]
    if len(filtered_data_los) > 0:
        p_switch_los = (filtered_data_los[f"{data_select}"] == 1).sum() / len(filtered_data_los)  # 1 = switch
    else:
        p_switch_los = 'None'

    data_select = "stay_switch_two"
    filtered_data_per = data_set[(data_set['Blocks'] == target_block) &
                                     (data_set['pre_wl_two'] == -2)]
    if len(filtered_data_per) > 0:
        p_perseveration  = (filtered_data_per[f"{data_select}"] == 0).sum() / len(filtered_data_per)  # 0 = perservation
    else:
        p_perseveration = 'None'
    return p_switch_all, p_switch_win, p_switch_los, p_perseveration, action
def PRL_SWITCH_PERSERVA_calculate_all(data_set):
    data_select = "stay_switch_one"
    action = "PRL_overall"
    filtered_data_all = data_set
    if len(filtered_data_all) > 0:
        p_switch_all = (filtered_data_all[f"{data_select}"] == 1).sum() / len(filtered_data_all)  # 1 = switch
    else:
        p_switch_all = 'None'

    filtered_data_win = data_set[(data_set['pre_wl_one'] == 1)]
    if len(filtered_data_win) > 0:
        p_switch_win = (filtered_data_win[f"{data_select}"] == 1).sum() / len(filtered_data_win)  # 1 = switch
    else:
        p_switch_win = 'None'

    filtered_data_los = data_set[(data_set['pre_wl_one'] == -1)]
    if len(filtered_data_los) > 0:
        p_switch_los = (filtered_data_los[f"{data_select}"] == 1).sum() / len(filtered_data_los)  # 1 = switch
    else:
        p_switch_los = 'None'

    data_select = "stay_switch_two"
    filtered_data_per = data_set[(data_set['pre_wl_two'] == -2)]
    if len(filtered_data_per) > 0:
        p_perseveration = (filtered_data_per[f"{data_select}"] == 0).sum() / len(filtered_data_per)  # 0 = perservation
    else:
        p_perseveration = 'None'
    return p_switch_all, p_switch_win, p_switch_los, p_perseveration, action


def PRL_main (filename, input_directory, target_blocks_P, df_list, mapping_list_ss, mapping_list_wl):
    parts = re.split(r'[_\.]', filename)  # Split the path by '/'
    # print (parts[-4])
    ID = parts[-5]  # Extract ID
    condition = parts[-4]  # Extract Condition
    csv_PRL_path = f"{input_directory}/{filename}"
    data_PRL = PRL_reading(csv_PRL_path)
    for new_c_name, pre_line in mapping_list_ss.items():
        stay_pers_PRL(data_PRL, new_c_name, pre_line)
    for new_c_name, pre_line in mapping_list_wl.items():
        pre_win_loss_PRL(data_PRL, new_c_name, pre_line)
    for target_block in target_blocks_P:
        if target_block == 'OVERALL':
            p_switch_all, p_switch_win, p_switch_los, p_perseveration, action = PRL_SWITCH_PERSERVA_calculate_all(
                data_PRL)
            accuracy = PRL_accuracy_calculate(data_PRL, target_block)
        else:
            p_switch_all, p_switch_win, p_switch_los, p_perseveration, action = PRL_SWITCH_PERSERVA_calculate_block(
                data_PRL, target_block)
            accuracy = PRL_accuracy_calculate (data_PRL,target_block)
        df = {
            'ID': ID,
            'condition': condition,
            'action': f"PRL_{action}",
            'ACC': accuracy,
            'p_switch_all': p_switch_all,
            'p_switch_win': p_switch_win,
            'p_switch_los': p_switch_los,
            'p_perseveration': p_perseveration
        }
        df_list.append(df)
    print(f"{filename}")
# input_directory = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\N1\CS"
# filename = 'N1_CS_P_PRL.csv'
# df_list = []
# PRL_main (filename, input_directory, target_blocks_P, df_list, mapping_list_ss, mapping_list_wl)
# df_list = pd.DataFrame(df_list)
# print (df_list)

