import sys
import os
import time

sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
import numpy as np
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import warnings

warnings.filterwarnings('ignore')

# ================= 配置区 =================
FILE_PATH = r"E:\表情模仿2\多维特征提取\All_Trials_MultiDim_Features1.xlsx"
CSV_CACHE = r"D:\表情模仿2机器\data_cache.csv"
OUTPUT_DIR = r"D:\表情模仿2机器"

SELECTED_FEATURES = [
    'AU06_r_Slope',
    'AU06_r_TimeToPeak',
    'EAR_Peak',
    'EAR_Slope',
    'Eye_Opening_Degree_Peak',
    'Eyelid_Distance_Slope',
    'AU04_r_TimeToPeak'
]

TARGET_COLUMN = 'Empathy_Group'
GROUP_COLUMN = 'Subject'
CONDITION_COLUMN = 'condition'
SELECTED_CONDITIONS = ['happy40', 'sad40', 'fear40', 'happy60', 'sad60', 'fear60', 'neutral']
# ==========================================

def load_data():
    """读取数据，优先使用 CSV 缓存加速"""
    if os.path.exists(CSV_CACHE):
        print(f"从 CSV 缓存读取: {CSV_CACHE}")
        return pd.read_csv(CSV_CACHE)
    else:
        print(f"首次读取 Excel 文件 (较慢，约需几分钟)...")
        t0 = time.time()
        df = pd.read_excel(FILE_PATH, engine='openpyxl')
        elapsed = time.time() - t0
        print(f"  Excel 读取完成，耗时 {elapsed:.1f} 秒")
        # 缓存为 CSV
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        df.to_csv(CSV_CACHE, index=False)
        print(f"  已缓存为 CSV: {CSV_CACHE}")
        return df

def evaluate_model_loso(model, X, y, groups):
    """Leave-One-Subject-Out 交叉验证"""
    logo = LeaveOneGroupOut()
    
    y_true_all = []
    y_pred_all = []
    y_prob_all = []

    n_splits = len(np.unique(groups))
    for i, (train_idx, test_idx) in enumerate(logo.split(X, y, groups)):
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]

        scaler = StandardScaler()
        X_train_s = scaler.fit_transform(X_train)
        X_test_s = scaler.transform(X_test)

        model.fit(X_train_s, y_train)
        
        y_pred = model.predict(X_test_s)
        y_pred_all.extend(y_pred)
        
        if hasattr(model, "predict_proba"):
            y_prob_all.extend(model.predict_proba(X_test_s)[:, 1])
        else:
            y_prob_all.extend(model.decision_function(X_test_s))
            
        y_true_all.extend(y_test)

        # 进度提示 (每5个被试打印一次)
        if (i + 1) % 5 == 0 or (i + 1) == n_splits:
            print(f"    Fold {i+1}/{n_splits} done", flush=True)

    acc = accuracy_score(y_true_all, y_pred_all)
    prec = precision_score(y_true_all, y_pred_all, zero_division=0)
    rec = recall_score(y_true_all, y_pred_all, zero_division=0)
    f1 = f1_score(y_true_all, y_pred_all, zero_division=0)
    
    try:
        auc = roc_auc_score(y_true_all, y_prob_all)
    except:
        auc = np.nan

    return acc, prec, rec, f1, auc

def main():
    print("=" * 60)
    print("  LOSO-CV Machine Learning Pipeline (Filtered Conditions)")
    print("=" * 60)
    
    df = load_data()
    print(f"数据表形状: {df.shape}")

    # 检查列
    required_cols = SELECTED_FEATURES + [TARGET_COLUMN, GROUP_COLUMN, CONDITION_COLUMN]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        print(f"数据表中缺少以下列: {missing_cols}")
        return

    # 筛选指定条件的试次
    df_filtered = df[df[CONDITION_COLUMN].isin(SELECTED_CONDITIONS)].copy()
    print(f"筛选条件: {SELECTED_CONDITIONS}")
    print(f"筛选后试次数: {len(df_filtered)} (原始: {len(df)})")
    print(f"各条件试次数: {dict(df_filtered[CONDITION_COLUMN].value_counts())}")

    analysis_df = df_filtered[required_cols].dropna()
    X = analysis_df[SELECTED_FEATURES].values
    y = analysis_df[TARGET_COLUMN].values
    groups = analysis_df[GROUP_COLUMN].values
    
    num_subjects = len(np.unique(groups))
    print(f"有效 Trials: {len(X)}")
    print(f"有效被试数: {num_subjects}")
    print(f"标签分布: {dict(zip(*np.unique(y, return_counts=True)))}")
    print(f"特征: {SELECTED_FEATURES}")
    print(f"\n开始 LOSO-CV ...\n")

    models = {
        "Logistic Regression": LogisticRegression(random_state=42),
        "SVM (Linear)": SVC(kernel='linear', probability=True, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)
    }

    results = []
    for name, model in models.items():
        print(f"--- {name} ---", flush=True)
        t0 = time.time()
        acc, prec, rec, f1, auc = evaluate_model_loso(model, X, y, groups)
        elapsed = time.time() - t0
        print(f"  完成，耗时 {elapsed:.1f}s  |  Acc={acc*100:.2f}%  F1={f1:.4f}  AUC={auc:.4f}\n")
        results.append({
            "Model": name,
            "Accuracy": f"{acc*100:.2f}%",
            "Precision": f"{prec:.4f}",
            "Recall": f"{rec:.4f}",
            "F1": f"{f1:.4f}",
            "AUC": f"{auc:.4f}"
        })

    # 结果汇总
    print("=" * 60)
    print("  LOSO-CV Trial-Level Results")
    print("=" * 60)
    results_df = pd.DataFrame(results)
    print(results_df.to_string(index=False))

    # 保存 Excel
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, "LOSO_CV_Results_filtered.xlsx")
    results_df.to_excel(output_path, index=False)
    print(f"\n结果已保存至: {output_path}")

if __name__ == "__main__":
    main()
