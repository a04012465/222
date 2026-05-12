import sys
import os

# Force utf-8 output
sys.stdout.reconfigure(encoding='utf-8')

FILE_PATH = r"E:\表情模仿2\多维特征提取\All_Trials_MultiDim_Features1.xlsx"

print(f"File exists: {os.path.exists(FILE_PATH)}")
print(f"File size: {os.path.getsize(FILE_PATH) / (1024*1024):.1f} MB")

print("Reading Excel file with openpyxl engine...")
import pandas as pd
df = pd.read_excel(FILE_PATH, engine='openpyxl')
print(f"Shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(f"First 3 rows:")
print(df.head(3).to_string())
