ids = {
        "N1","N2", "N3", "N4", "N5",
        "N6","N7","N8","N9","N10",
        "N11","N12","N13","N14","N15",
        "N16","N17","N18","N19","N20",
        "N21","N22","N23","N24","N25",
        "N26","N27","N28","N29","N30",
        "N31","N32","N33","N34","N35",
        "N36","N37","N38","N39", "N40"
       }
# ids = {
#         "N1", "N2"
#         # "N6","N7","N8","N9","N10",
#         # "N11","N12","N13","N14","N15",
#         # "N16","N17","N18","N19","N20",
#         # "N21","N22","N23","N24","N25",
#         # "N26","N27","N28","N29","N30",
#         # "N31","N32","N33","N34","N35",
#         # "N36","N37","N38","N39", "N40"
#        }
# conditions = {"CC", "CS"}
#ids = {"N4"}
conditions_FT = {"FT"}

base_directory = r"D:\data_flight\Data"
base_directory_txt = r"D:\data_flight\Data"

# "D:\data_flight"
input_directories = []

for ID in ids:
    for condition in conditions_FT:
        input_directory = f"{base_directory}/{ID}/{condition}"
        parts = input_directory.split('/')
        ID = parts[-2]  # Extract ID
        condition = parts[-1]
        # print (f"{ID} and {condition}")
        # print(f"input_directory:{input_directory}")
        input_directories.append(input_directory)

ft_session_list = {
    "FT_FL_L1",
    "FT_FL_L2",
    "FT_FL_L3",
    "FT_FL_L4",
    "FT_FL_L5",
    "FT_FL_L6",
    "FT_F02_T1",
    "FT_F03_T2",
    "FT_F02_T2"
}
