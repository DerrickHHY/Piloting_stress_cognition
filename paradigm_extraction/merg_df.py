import pandas as pd

def merge_actions(stroop_file_path, save_file_path):
    # Load the data from the CSV file
    data = pd.read_csv(stroop_file_path)
    # Filter for condition CC
    cc_data = data[data['condition'] == 'CC']

    overall_cc_data  = cc_data.groupby(['ID'], as_index=False).agg({
        'ACC': 'mean',
        'ACC_congruent': 'mean',
        'ACC_incongruent': 'mean',
        'RT': 'mean',
        'RT_congruent': 'mean',
        'RT_incongruent': 'mean',
        'missing': 'mean'
    })
    overall_cc_data ['action'] = 'Stroop_Overall'
    overall_cc_data ['condition'] = 'CC'  # Keeping the condition as CC

    #_________________________________
    cs_data = data[data['condition'] == 'CS']
    overall_cs_data = cs_data.groupby(['ID'], as_index=False).agg({
        'ACC': 'mean',
        'ACC_congruent': 'mean',
        'ACC_incongruent': 'mean',
        'RT': 'mean',
        'RT_congruent': 'mean',
        'RT_incongruent': 'mean',
        'missing': 'mean'
    })
    overall_cs_data['action'] = 'Stroop_Overall'
    overall_cs_data['condition'] = 'CS'

    final_data = pd.concat([data, overall_cc_data, overall_cs_data], ignore_index=True)
    # print (data)
    # print('_' * 50)
    # print(overall_cc_data)
    # print('_'*50)
    # print (overall_cs_data)
    # print('_' * 50)
    # print(final_data)
    final_data.to_csv(save_file_path, index=False)

    return final_data

# Example usage
stroop_file_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\data_extraction\Stroop.csv"  # Replace with your actual CSV file path
save_file_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\data_extraction\Stroop.csv"  # Replace with your desired save path

# Call the function to merge actions
merged_data = merge_actions(stroop_file_path, save_file_path)
