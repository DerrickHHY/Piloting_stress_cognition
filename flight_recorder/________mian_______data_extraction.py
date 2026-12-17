import pandas as pd
import os
from flight_recorder.functions.path_deviation_calculating_cut_distancebase import intergration_mian
from flight_recorder.functions.wp_df_list_froming import capruring_cloeset_point_mian, verify_milliseconds_match
from flight_recorder.functions.__F__df_read_proce import read_process
# from paradigm_extraction.variables import input_directories, ft_session_list
from flight_recorder.variables import input_directories, ft_session_list
# ft_csv_path = r"C:\Users\26060\OneDrive\Desktop\data_flight\Data\N1\FT\N1_FT_F02_T1.csv"
csv_file_path = r"D:\data_flight\Data\data_extraction"
waypoints = [
    [31.1838702434554, 121.337048346467, 8.25, 'Departure'],  # Departure #0
    [31.145, 121.79333333333334, 0.00, 'Destination'],  # Destination #1
    [31.287225, 121.32988611111111, 1250.00, 'Waypoint 1'],  # Waypoint 1 #2
    [31.324166666666667, 121.4095, 2200.00, 'Waypoint 2'],  # Waypoint 2  #3
    [31.334, 121.62166666666667, 3000.00, 'Waypoint 3'],  # Waypoint 3    #4
    [31.313505555555555, 121.68778888888889, 2350.00, 'Waypoint 4'],  # Waypoint 4 #5
    [31.275141666666666, 121.7326361111111, 1700.00, 'Waypoint 5'],  # Waypoint 5 #6
    [31.21811388888889, 121.75775833333333, 950.00, 'Waypoint 6']  # Waypoint 6    #7
]
# after the function of 'df_flight_clening' the new 'waypoints' will be like the following
# two new line for WP0.6 afther the 'ISGROND' turn to 0 during take-off; and the WP6.5, before the 'ISGROUND' turn to 1 during landing
# the index num ofr WP0.5 should be [-2] t
        # waypoints = [
                        # 0 [31.145, 121.79333333333334, 0.0, 'Destination'],
                        # 1 [31.1838702434554, 121.337048346467, 8.25, 'Departure'],
                        # 2 [31.287225, 121.32988611111111, 1250.0, 'Waypoint 1'],
                        # 3 [31.324166666666667, 121.4095, 2200.0, 'Waypoint 2'],
                        # 4 [31.334, 121.62166666666667, 3000.0, 'Waypoint 3'],
                        # 5 [31.313505555555555, 121.68778888888889, 2350.0, 'Waypoint 4'],
                        # 6 [31.275141666666666, 121.7326361111111, 1700.0, 'Waypoint 5'],
                        # 7 [31.21811388888889, 121.75775833333333, 950.0, 'Waypoint 6'],
                        # 8 [31.187683136039823, 121.3368643946272, 10.576718698046042, 'WP0.5'],
                        # 9 [31.15590087468665, 121.78820596039236, 14.72298498701353, 'WP6.5']
                        # ]
        # wp_match_list = {8:2 # wp0.5: wp1
        # #             ,2:3 # wp1: wp2
        # #             ,3:4 # wp2: wp3
        # #             ,4:5 # wp3: wp4
        # #             ,5:6# wp4: wp5
        # #             ,6:7# wp5: wp6
        # #             ,7:9# wp6: wp6.5
        # #               }
target_wps = [
                'WP1',
                'WP2',
                'WP3',
                'WP4',
                'WP5',
                'WP6',
                ]

wp_match_list = {0: 2  # wp0.5: wp1
                , 2: 3  # wp1: wp2
                , 3: 4  # wp2: wp3
                , 4: 5  # wp3: wp4
                , 5: 6  # wp4: wp5
                , 6: 7  # wp5: wp6
                , 7: 1  # wp6: wp6.5
                             }
df_path_overall = pd.DataFrame()
df_path_merge_overall = pd.DataFrame()

for input_directory in input_directories:
    if os.path.exists(input_directory):
        # Loop through all TXT files in the target directory
        for filename in os.listdir(input_directory):
            if filename.endswith('.csv'):
                waypoints = [
                    [31.1838702434554, 121.337048346467, 8.25, 'Departure'],  # Departure
                    [31.145, 121.79333333333334, 0.00, 'Destination'],  # Destination
                    [31.287225, 121.32988611111111, 1250.00, 'Waypoint 1'],  # Waypoint 1
                    [31.324166666666667, 121.4095, 2200.00, 'Waypoint 2'],  # Waypoint 2
                    [31.334, 121.62166666666667, 3000.00, 'Waypoint 3'],  # Waypoint 3
                    [31.313505555555555, 121.68778888888889, 2350.00, 'Waypoint 4'],  # Waypoint 4
                    [31.275141666666666, 121.7326361111111, 1700.00, 'Waypoint 5'],  # Waypoint 5
                    [31.21811388888889, 121.75775833333333, 950.00, 'Waypoint 6']  # Waypoint 6
                ]
                if any(identifier in filename for identifier in ft_session_list):
                    if "FT_F02_T2" in filename:
                        print(f"wrong_name：{filename}")

                    ft_csv_path = f'{input_directory}/{filename}'
                    print (f"{ft_csv_path}")
                    # #__________________forming the wp_df_list, which captioning the cloested point's information_____________________
                    df_fligt = read_process(ft_csv_path)  # read then transform time then compress whole data frame
                    # print (df_fligt)
                    wp_df_list = []
                    threshold = 0.003  # (def calculate_segment_deviation_normalize)
                    df_fligt, wp_df_list, waypoints = capruring_cloeset_point_mian(waypoints, target_wps, df_fligt,
                                                                                   wp_df_list, threshold, ft_csv_path,
                                                                                   type='formal')
                    # print (wp_df_list)
                    # print (df_fligt)
                    # print (wp_df_list)
                    # print(waypoints)

                    verify_milliseconds_match(wp_df_list, df_fligt)

                    # --------------obtain the path deviation based lon and lat -----------------
                    # df_path_sublist = path_deviation_main(df_fligt, wp_df_list, waypoints, ft_csv_path)
                    df_path_sublist = intergration_mian(df_fligt, wp_df_list, waypoints, ft_csv_path)
                    df_modified = df_path_sublist.copy()
                    df_modified.loc[df_modified['stage'] == 'WP6_WP6.5', 'alt_deviation'] = 0
                    df_merged = df_modified.groupby(['ID', 'condition', 'action'], as_index=False).agg({
                        'path_rmse': 'sum',
                        'land_s_n': 'sum',
                        'normalize_deviation': 'sum',
                        'alt_deviation': 'sum',
                        'jerk': 'sum',
                        'jerk_HP': 'sum',
                        'jerk_LP': 'sum'
                    })

                    df_path_overall = pd.concat([df_path_overall, df_path_sublist], ignore_index=True)
                    df_path_merge_overall = pd.concat([df_path_merge_overall, df_merged], ignore_index=True)


csv_file_path_long = f"{csv_file_path}\\ft_data_long_cutting_distbase.csv"
csv_file_path_short = f"{csv_file_path}\\ft_data_short_cutting_distbase.csv"
df_path_overall.to_csv(csv_file_path_long, index=False)
df_path_merge_overall.to_csv(csv_file_path_short, index=False)


