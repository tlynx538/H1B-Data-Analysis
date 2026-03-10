import requests
import json
import re 


with open('../data/file_paths.json', 'r') as file:
    data = json.load(file)

# filter out disclosure data
disclosure_data = {}
for key,value in data.items():
    if re.match('^LCA_Disclosure_Data_FY*',key):
        disclosure_data[key] = value 

total_files = len(disclosure_data.keys())
print("Files to process: ", total_files)
file_count = 1

# download files from filtered values
for url in disclosure_data.values():
    filename = url.split("/")[-1]
    print(f"Downloading File: {file_count}/{total_files} ", filename)
    r = requests.get(url, stream=True)

    with open('../data/'+filename, mode="wb") as file:
        for chunk in r.iter_content(chunk_size=10 * 1024):
                file.write(chunk)
    file_count += 1


