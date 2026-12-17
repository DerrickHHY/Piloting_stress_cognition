import pandas as pd
from N_Back_script import NBack_reading, target_blocks_N
path= r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\N6\CC\N6_CC_P_NB_FULL.csv"
csv_file_path_testing = r"C:\Users\26060\OneDrive\Desktop\N_Back_testing.csv"
data_NBACK= NBack_reading(path)

# data_NBACK.to_csv(csv_file_path_testing, index=False)
for i, target_block in enumerate(target_blocks_N):
    print (f"i= {i}___________")
    sta_row = i*42
    end_row = (i+1)*42 -1
    print(f"i= {sta_row}___________")
    print(f"i= {end_row}___________")
    filtered_df = data_NBACK.loc[sta_row:end_row]
    print(filtered_df)