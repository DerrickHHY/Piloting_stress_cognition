import pandas as pd
import numpy as np
from variables import input_directories
import os
import re
from N_Back_script import Nback_main, target_blocks_N,NBack_reading, Nback_accuracy_calculate, Nback_reactime_filting, Nback_reactime_calculate
from STROOP_script import  Stroop_main , target_blocks_S, Stroop_reading, Stroop_reactime_filting, Stroop_reactime_calculate, Stroop_accuracy_calculate
from PRL_script import  PRL_main, target_blocks_P, mapping_list_ss, mapping_list_wl
#csv_file_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\data_extraction\testing.csv"

# for N_back need the part of audiotoray accuracy and rt
# for the PRL, need modify the psychopy program to correctly record the reactim, and current def maim prl has not referred to the RT
paradigm_file_types = ['_P_NB_FULL.csv']
# paradigm_file_types = ['_P_NB_FULL.csv', '_P_STR.csv', '_P_PRL.csv']
# paradigm_file_types = ['_P_STR.csv', '_P_PRL.csv']
for paradigm_file_type in paradigm_file_types:
    csv_file_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\data_extraction\primary_data"
    print(f"OVERALL:{paradigm_file_type}")
    df_list = []
    if paradigm_file_type == '_P_NB_FULL.csv':
        saving_name = "N_back"
    else:
        if paradigm_file_type == '_P_STR.csv':
            saving_name = "Stroop"
        else: # paradigm_file_type == '_P_PRL.csv'
            saving_name = "PRL"

    for input_directory in input_directories:
        # Check if the target directory exists
        if os.path.exists(input_directory):
            # Loop through all files in the target directory
            for filename in os.listdir(input_directory):
                if filename.endswith(paradigm_file_type) : # only the txt files have been cleaned will be included for further analysis
                    if saving_name == "N_back":
                        Nback_main(filename, input_directory, target_blocks_N, df_list)
                        #print (f"N_back-----------{filename}")
                    else:
                        if saving_name == "Stroop":
                            #print (f"filename: {filename}, input_directory:{input_directory}")
                            Stroop_main(filename, input_directory, target_blocks_S, df_list)
                            #print(f"Stroop-----------{filename}")
                        else: # saving_name == "PRL"
                            PRL_main (filename, input_directory, target_blocks_P, df_list, mapping_list_ss, mapping_list_wl)
    csv_file_path_sec = f"{csv_file_path}\\{saving_name}.csv"
    df_list = pd.DataFrame(df_list)
    #print(df_list)
    df_list.to_csv(csv_file_path_sec, index=False)
    print (f"{saving_name} extraction has done")
    print ("_"*50)
    # #loop end at here
