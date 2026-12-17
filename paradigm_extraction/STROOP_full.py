import pandas as pd
import os
import re
from variables import input_directories


def Stroop_reading (csv_STR_path):
    desired_columns = ['condition', 'congruent', 'block', 'corr', 'resp.rt']
    # congrunet : 1 = congruent, 0 = incongruent
    data_Stroop = pd.read_csv(csv_STR_path)
    data_Stroop = data_Stroop[desired_columns]
    data_Stroop = data_Stroop.dropna()
    data_Stroop['resp.rt'] = data_Stroop['resp.rt'] * 1000

    return data_Stroop
def Stroop_reactime_filting (data_set, data_select, missing_tyle = '[]'):

    data_set_clean = data_set[(data_set[f"{data_select}"] != missing_tyle)]
    missing_resp_num = len(data_set) - len(data_set_clean)
    return data_set_clean, data_select, missing_resp_num
def Stroop_reactime_calculate (data_set, target_block):

    data_select = "resp.rt"
    filtered_data = data_set[(data_set['block'] == target_block)]
    filtered_data, data_select,missing_resp_num_all = Stroop_reactime_filting(filtered_data, data_select, missing_tyle = '[]')

    mean_rt = filtered_data["resp.rt"].mean()
    std_rt = filtered_data["resp.rt"].std()
    lower_bound = 250
    upper_bound = mean_rt + 3 * std_rt
    filtered_data_final = filtered_data[(filtered_data["resp.rt"] >= lower_bound) & (filtered_data["resp.rt"] <= upper_bound)]
    missing_resp_num_all = missing_resp_num_all+ len(filtered_data)- len(filtered_data_final)

    # rt_all = filtered_data[f"{data_select}"]
    # rt_all = [float(item) for item in rt_all]
    # rt_all = [int(float(item)) for item in rt_all]
    # if len(rt_all) > 0:
    #     rt_all = sum(rt_all) / len(rt_all)
    # else:
    #     rt_all = 0
    #
    # filtered_data_con = data_set[(data_set['block'] == target_block) &
    #                            (data_set['congruent'] == 1)]
    # filtered_data_con,data_select,missing_resp_num_con= Stroop_reactime_filting(filtered_data_con, data_select, missing_tyle='[]')
    # rt_congruent = filtered_data_con[f"{data_select}"]
    # rt_congruent = [float(item) for item in rt_congruent]
    # rt_congruent = [int(float(item)) for item in rt_congruent]
    #
    # if len(rt_congruent) > 0:
    #     rt_congruent = sum(rt_congruent) / len(rt_congruent)
    # else:
    #     rt_congruent = 0
    #
    # filtered_data_incon = data_set[(data_set['block'] == target_block) &
    #                            (data_set['congruent'] == 0)]
    # filtered_data_incon,data_select,missing_resp_num_incon= Stroop_reactime_filting(filtered_data_incon, data_select, missing_tyle='[]')
    # rt_incongruent = filtered_data_incon[f"{data_select}"]
    # rt_incongruent = [float(item) for item in rt_incongruent]
    # rt_incongruent = [int(float(item)) for item in rt_incongruent]
    #
    # if len(rt_incongruent) > 0:
    #     rt_incongruent = sum(rt_incongruent) / len(rt_incongruent)
    # else:
    #     rt_incongruent = 0

    return filtered_data_final, missing_resp_num_all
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
def Stroop_main_full (filename, input_directory, target_blocks_S, df_list):
    print (filename)
    parts = re.split(r'[_\.]', filename)  # Split the path by '/'
    # print (parts[-4])
    ID = parts[-5]  # Extract ID
    condition = parts[-4]  # Extract Condition
    csv_Stroop_path = f"{input_directory}/{filename}"
    data_Stroop = Stroop_reading(csv_Stroop_path)
    # print(f"{filename}")
    for target_block in target_blocks_S:
        filtered_df,missing_resp_num_all = Stroop_reactime_calculate(data_Stroop, target_block)
        filtered_df = filtered_df.rename(columns={"condition": "trail_condition"})
        filtered_df["ID"] = ID
        filtered_df["condition"] = condition
        filtered_df["missing"] = missing_resp_num_all
        # print (filtered_df)
        df_list.append(filtered_df)
if __name__ == "__main__":
    csv_file_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\data_extraction\primary_data"
    saving_name = "Stroop_full"
    # input_directories=['C:/Users/26060/OneDrive/Desktop/data_flight/Data/N5/CS']
    target_blocks_S = ["1", "2"]
    df_list = []
    paradigm_file_type = '_P_STR.csv'
    for input_directory in input_directories:
        if os.path.exists(input_directory):
            for filename in os.listdir(input_directory):
                if filename.endswith(paradigm_file_type):
                    Stroop_main_full(filename, input_directory, target_blocks_S, df_list)

    csv_file_path_sec = f"{csv_file_path}\\{saving_name}.csv"
    df_list = pd.concat(df_list, ignore_index=True)
    df_list.to_csv(csv_file_path_sec, index=False)
