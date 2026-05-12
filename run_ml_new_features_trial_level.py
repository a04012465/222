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
CSV_CACHE = r"D:\表情模仿2机器\data_cache.csv"
OUTPUT_DIR = r"D:\表情模仿2机器"

TARGET_COLUMN = 'Empathy_Group'
GROUP_COLUMN = 'Subject'

# 用户请求的基础特征前缀
base_features = [
    'AU01', 'AU02', 'AU04', 'AU05', 'AU07', 'AU43', 'AU45', 
    'EAR', 'Eye_Opening_Degree', 'Eyelid_Distance'
]

# 我们需要的后缀组合
suffixes_au = ['_r_Slope', '_r_Peak', '_r_TimeToPeak']
suffixes_other = ['_Slope', '_Peak', '_TimeToPeak']
# ==========================================

def evaluate_model_loso(model, X, y, groups):
    """Trial-Level 的留一被试法交叉验证 (LOSO-CV)"""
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
    print("=" * 70)
    print("  Trial-Level ML Evaluation with Target Multi-Features (LOSO-CV)")
    print("=" * 70)
    
    if not os.path.exists(CSV_CACHE):
        print(f"❌ 找不到数据缓存 {CSV_CACHE}，请先生成。")
        return
        
    print(f"🌍 从 CSV 缓存加载数据...")
    df = pd.read_csv(CSV_CACHE)
    print(f"  原始数据总条目: {df.shape}")

    # 动态拼接特征列表并检查是否存在于数据集中
    requested_features = []
    for bf in base_features:
        if bf.startswith('AU'):
            for suf in suffixes_au:
                requested_features.append(bf + suf)
        else:
            for suf in suffixes_other:
                requested_features.append(bf + suf)

    # 过滤出数据表中真实存在的特征
    valid_features = [f for f in requested_features if f in df.columns]
    missing_features = [f for f in requested_features if f not in df.columns]
    
    print("\n🔍 特征检查:")
    if missing_features:
        print(f"  ⚠️ 以下请求的特征在数据集中不存在，将自动跳过:")
        for mf in missing_features:
            print(f"     - {mf}")
    
    print(f"  ✅ 最终将使用的有效特征 ({len(valid_features)}维):")
    print(f"     {valid_features}\n")

    if not valid_features:
        print("❌ 没有有效特征参与训练。")
        return

    # 数据清理 (剔除含空值的试次)
    required_cols = valid_features + [TARGET_COLUMN, GROUP_COLUMN]
    analysis_df = df[required_cols].dropna()

    X = analysis_df[valid_features].values
    y = analysis_df[TARGET_COLUMN].values
    groups = analysis_df[GROUP_COLUMN].values

    num_subjects = len(np.unique(groups))
    print(f"📊 数据情况 (Trial-Level):")
    print(f"  分析总试次数: {len(X)}")
    print(f"  有效被试数: {num_subjects}")
    print(f"  标签分布: {dict(zip(*np.unique(y, return_counts=True)))}\n")

    # 使用最近一次反馈中非常稳健的参数
    models = {
        "Logistic Regression": LogisticRegression(C=0.1, class_weight='balanced', random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=3, min_samples_leaf=5, class_weight='balanced', random_state=42),
        "SVM (Linear)": SVC(kernel='linear', C=0.1, class_weight='balanced', probability=True, random_state=42)
    }

    results = []
    for name, model in models.items():
        print(f"⚙️ 正在训练与测试: {name}")
        t0 = time.time()
        acc, prec, rec, f1, auc = evaluate_model_loso(model, X, y, groups)
        elapsed = time.time() - t0
        print(f"  -> 完成! 耗时 {elapsed:.2f}s | Acc={acc*100:.2f}%, F1={f1:.4f}, AUC={auc:.4f}\n")
        
        results.append({
            "Model": name,
            "Accuracy": f"{acc*100:.2f}%",
            "Precision": f"{prec:.4f}",
            "Recall": f"{rec:.4f}",
            "F1": f"{f1:.4f}",
            "AUC": f"{auc:.4f}",
            "Train_Time(s)": f"{elapsed:.1f}"
        })

    # 格式化输出
    print("\n" + "=" * 70)
    print("🏆 全局试次级交叉验证结果 (Trial-Level LOSO-CV) - 新特征集")
    print("=" * 70)
    results_df = pd.DataFrame(results)
    print(results_df.to_string(index=False))

    # 保存
    output_path = os.path.join(OUTPUT_DIR, "LOSO_CV_TrialLevel_NewFeatures_Results.xlsx")
    results_df.to_excel(output_path, index=False)
    print(f"\n✅ 结果已成功存入: {output_path}")

if __name__ == "__main__":
    main()
