import sys
import os
import time

sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
import numpy as np
from sklearn.model_selection import LeaveOneOut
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

TARGET_COLUMN = 'Empathy_Group'
GROUP_COLUMN = 'Subject'
CONDITION_COLUMN = 'condition'

# 指定保留的条件
SELECTED_CONDITIONS = ['happy40', 'sad40', 'fear40', 'happy60', 'sad60', 'fear60', 'neutral']

# 给每种情感设定独立的条件前缀和特征
EMOTION_CONFIGS = {
    "Happy": {
        "condition_prefix": "happy",
        "features": [
            'AU06_r_Slope', 'AU06_r_TimeToPeak', 'EAR_Peak', 'EAR_Slope', 
            'Eye_Opening_Degree_Peak', 'Eyelid_Distance_Slope'
        ]
    },
    "Sad": {
        "condition_prefix": "sad",
        "features": [
            'AU15_r_Slope', 'AU04_r_TimeToPeak', 'Eye_Opening_Degree_Peak', 
            'EAR_Peak', 'EAR_Slope', 'Eyelid_Distance_Slope'
        ]
    },
    "Fear": {
        "condition_prefix": "fear",
        "features": [
            'EAR_Slope', 'Eye_Opening_Degree_Peak', 'Eyelid_Distance_Slope', 
            'AU06_r_Slope', 'AU06_r_Mean'
        ]
    },
    "Neutral": {
        "condition_prefix": "neutral",
        "features": [
            'AU06_r_TimeToPeak', 'AU06_r_Slope', 'AU04_r_TimeToPeak', 'Eye_Opening_Degree_Peak'
        ]
    }
}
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
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        df.to_csv(CSV_CACHE, index=False)
        print(f"  已缓存为 CSV: {CSV_CACHE}")
        return df

def evaluate_model_loo(model, X, y):
    """标准的留一法交叉验证 (Leave-One-Out)"""
    loo = LeaveOneOut()
    
    y_true_all = []
    y_pred_all = []
    y_prob_all = []

    for train_index, test_index in loo.split(X):
        X_train, X_test = X[train_index], X[test_index]
        y_train, y_test = y[train_index], y[test_index]

        # 数据标准化
        scaler = StandardScaler()
        X_train_s = scaler.fit_transform(X_train)
        X_test_s = scaler.transform(X_test)

        # 训练模型
        model.fit(X_train_s, y_train)
        
        # 预测这个留出的个体
        y_pred = model.predict(X_test_s)
        y_pred_all.extend(y_pred)
        
        # 获取预测概率 (用于AUC)
        if hasattr(model, "predict_proba"):
            y_prob_all.extend(model.predict_proba(X_test_s)[:, 1])
        else:
            y_prob_all.extend(model.decision_function(X_test_s))
            
        y_true_all.extend(y_test)

    # 汇总计算指标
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
    print("=" * 70)
    print("  Subject-Level Emotion-Specific Feature Models (LOO-CV) - Filtered 40/60/Neutral")
    print("=" * 70)
    
    df = load_data()
    print(f"原始数据表形状(试次级): {df.shape}\n")

    # 在执行聚合与情感划分之前，先进行总范围试次的过滤
    df = df[df[CONDITION_COLUMN].isin(SELECTED_CONDITIONS)].copy()
    print(f"筛选条件: {SELECTED_CONDITIONS}")
    print(f"筛选后试次数: {len(df)}")
    
    all_results = []

    for emotion, config in EMOTION_CONFIGS.items():
        print("*" * 60)
        print(f" 训练情感条件: {emotion}")
        print("*" * 60)
        
        prefix = config["condition_prefix"]
        features = config["features"]
        
        # 根据前缀进一步筛选出特定情感的试次 (因为之前已经筛选过40/60，所以这时候提取出来只有 e.g. happy40, happy60)
        df_filtered = df[df[CONDITION_COLUMN].astype(str).str.startswith(prefix)].copy()
        
        required_cols = features + [TARGET_COLUMN, GROUP_COLUMN]
        missing_cols = [col for col in required_cols if col not in df_filtered.columns]
        if missing_cols:
            print(f"  ❌ 缺失列: {missing_cols}，跳过此情感。")
            continue
            
        # 剔除这些特征为 NaN 的试次，避免后续聚合受影响
        analysis_df = df_filtered[required_cols].dropna()
        
        if len(analysis_df) == 0:
            print("  ❌ 剔除空值后没有可用数据，跳过此情感。")
            continue

        # 第二步：按被试聚合特征均值 (核心步骤)
        print("  正在按被试聚合特征均值...")
        subject_df = analysis_df.groupby([GROUP_COLUMN, TARGET_COLUMN])[features].mean().reset_index()

        X = subject_df[features].values
        y = subject_df[TARGET_COLUMN].values
        
        num_subjects = len(X)
        print(f"  特征列表: {features}")
        print(f"  包含的子条件: {df_filtered[CONDITION_COLUMN].unique().tolist()}")
        print(f"  聚合后的有效参与人数 (Samples): {num_subjects}")
        print(f"  标签分布: {dict(zip(*np.unique(y, return_counts=True)))}")

        if num_subjects < 5:
            print("  ❌ 被试数量过少，无法进行 LOOCV")
            continue

        # 使用调优后的模型参数
        models = {
            "Logistic Regression": LogisticRegression(C=0.1, class_weight='balanced', random_state=42),
            "SVM (Linear)": SVC(kernel='linear', C=0.1, class_weight='balanced', probability=True, random_state=42),
            "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=3, min_samples_leaf=5, class_weight='balanced', random_state=42)
        }

        print("\n  被试级模型评估中...")
        for name, model in models.items():
            t0 = time.time()
            acc, prec, rec, f1, auc = evaluate_model_loo(model, X, y)
            elapsed = time.time() - t0
            print(f"  -> {name:<20} 耗时{elapsed:.2f}s | Acc={acc*100:5.2f}%, F1={f1:.4f}, AUC={auc:.4f}")
            
            all_results.append({
                "Emotion": emotion,
                "Model": name,
                "Accuracy": f"{acc*100:.2f}%",
                "Precision": f"{prec:.4f}",
                "Recall": f"{rec:.4f}",
                "F1": f"{f1:.4f}",
                "AUC": f"{auc:.4f}"
            })
        print()

    # 结果汇总
    print("=" * 70)
    print("  LOO-CV Subject-Level Results Summary (Filtered)")
    print("=" * 70)
    results_df = pd.DataFrame(all_results)
    print(results_df.to_string(index=False))

    # 保存 Excel
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    output_path = os.path.join(OUTPUT_DIR, "LOOCV_SubjectLevel_Filtered_EmotionSpecific_Results.xlsx")
    results_df.to_excel(output_path, index=False)
    print(f"\n全部结果已保存至: {output_path}")

if __name__ == "__main__":
    main()
