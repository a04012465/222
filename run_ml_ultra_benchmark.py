import sys
import os
import time

sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
import numpy as np
from sklearn.model_selection import LeaveOneOut, LeaveOneGroupOut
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
CONDITION_COLUMN = 'condition'

FILTERED_CONDITIONS = ['happy40', 'sad40', 'fear40', 'happy60', 'sad60', 'fear60', 'neutral']

# 根据用户的要求，提取每种情感的核心“基底指标”，然后用代码把四个后缀 (峰值、均值、斜率、达峰时间) 扩展出来
EMOTION_BASES = {
    "Happy": {
        "condition_prefix": "happy",
        "bases": ['AU06', 'EAR', 'Eye_Opening_Degree', 'Eyelid_Distance']
    },
    "Sad": {
        "condition_prefix": "sad",
        "bases": ['AU15', 'AU04', 'Eye_Opening_Degree', 'EAR', 'Eyelid_Distance']
    },
    "Fear": {
        "condition_prefix": "fear",
        "bases": ['EAR', 'Eye_Opening_Degree', 'Eyelid_Distance', 'AU06']
    },
    "Neutral": {
        "condition_prefix": "neutral",
        "bases": ['AU06', 'AU04', 'Eye_Opening_Degree']
    }
}

def expand_features(bases):
    features = []
    for b in bases:
        if b.startswith('AU'):
            features.extend([f"{b}_r_Peak", f"{b}_r_Mean", f"{b}_r_Slope", f"{b}_r_TimeToPeak"])
        else:
            features.extend([f"{b}_Peak", f"{b}_Mean", f"{b}_Slope", f"{b}_TimeToPeak"])
    return features

# ================= 核心验证引擎 =================

def evaluate_models(X, y, groups=None, level='subject'):
    y_true_dict = {name: [] for name in models.keys()}
    y_pred_dict = {name: [] for name in models.keys()}
    y_prob_dict = {name: [] for name in models.keys()}

    if level == 'subject':
        cv = LeaveOneOut()
        splits = list(cv.split(X))
    else:
        cv = LeaveOneGroupOut()
        splits = list(cv.split(X, y, groups))

    for train_idx, test_idx in splits:
        X_train, X_test = X[train_idx], X[test_idx]
        y_train, y_test = y[train_idx], y[test_idx]

        scaler = StandardScaler()
        X_train_s = scaler.fit_transform(X_train)
        X_test_s = scaler.transform(X_test)

        for name, model in models.items():
            model.fit(X_train_s, y_train)
            y_pred_dict[name].extend(model.predict(X_test_s))
            y_true_dict[name].extend(y_test)
            
            if hasattr(model, "predict_proba"):
                y_prob_dict[name].extend(model.predict_proba(X_test_s)[:, 1])
            else:
                y_prob_dict[name].extend(model.decision_function(X_test_s))

    results = {}
    for name in models.keys():
        true_all = y_true_dict[name]
        pred_all = y_pred_dict[name]
        prob_all = y_prob_dict[name]

        acc = accuracy_score(true_all, pred_all)
        prec = precision_score(true_all, pred_all, zero_division=0)
        rec = recall_score(true_all, pred_all, zero_division=0)
        f1 = f1_score(true_all, pred_all, zero_division=0)
        try:
            auc = roc_auc_score(true_all, prob_all)
        except:
            auc = np.nan

        results[name] = {"Accuracy": acc, "Precision": prec, "Recall": rec, "F1": f1, "AUC": auc}
        
    return results

# 初始化模型参数
models = {
    "Logistic Regression": LogisticRegression(C=0.1, class_weight='balanced', random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=3, min_samples_leaf=5, class_weight='balanced', random_state=42),
    "SVM (Linear)": SVC(kernel='linear', C=0.1, class_weight='balanced', probability=True, random_state=42)
}

def main():
    print("=" * 80)
    print("  ULTRA BENCHMARK: 巅峰组合测试")
    print("=" * 80)
    
    if not os.path.exists(CSV_CACHE):
        print(f"❌ 找不到数据 {CSV_CACHE}")
        return
        
    df_raw = pd.read_csv(CSV_CACHE)
    all_final_results = []
    
    benchmark_tasks = [
        {"desc": "全部强度 (All Intensities)", "filtered": False},
        {"desc": "仅过滤强度 (Filtered 40/60/Neutral)", "filtered": True}
    ]
    levels = ["Subject-Level", "Trial-Level"]

    for task in benchmark_tasks:
        print(f"\n██████ [{task['desc']}] ██████")
        
        if task['filtered']:
            df_working = df_raw[df_raw[CONDITION_COLUMN].isin(FILTERED_CONDITIONS)].copy()
        else:
            df_working = df_raw.copy()

        for level_name in levels:
            print(f"\n>>> 正在运行: {level_name}")

            for emotion, config in EMOTION_BASES.items():
                prefix = config["condition_prefix"]
                features = expand_features(config["bases"])
                
                # Check valid features
                valid_features = [f for f in features if f in df_working.columns]
                
                df_emo = df_working[df_working[CONDITION_COLUMN].astype(str).str.startswith(prefix)].copy()
                required_cols = valid_features + [TARGET_COLUMN, GROUP_COLUMN]
                analysis_df = df_emo[required_cols].dropna()

                if len(analysis_df) == 0:
                    continue

                if level_name == "Subject-Level":
                    # 聚合成被试级
                    agg_df = analysis_df.groupby([GROUP_COLUMN, TARGET_COLUMN])[valid_features].mean().reset_index()
                    X = agg_df[valid_features].values
                    y = agg_df[TARGET_COLUMN].values
                    groups = None
                    if len(X) < 5:
                        continue
                else:
                    # 保持试次级
                    X = analysis_df[valid_features].values
                    y = analysis_df[TARGET_COLUMN].values
                    groups = analysis_df[GROUP_COLUMN].values
                    if len(np.unique(groups)) < 5:
                        continue

                print(f"  [Emotion]: {emotion:<7} | Feat: {len(valid_features):<2} | Samples: {len(X)}")
                
                t0 = time.time()
                res_dict = evaluate_models(X, y, groups=groups, level='subject' if level_name == "Subject-Level" else "trial")
                elapsed = time.time() - t0
                
                for mod_name, metrics in res_dict.items():
                    all_final_results.append({
                        "Data_Scope": task['desc'],
                        "Eval_Level": level_name,
                        "Emotion": emotion,
                        "Num_Features": len(valid_features),
                        "Model": mod_name,
                        "Accuracy": f"{metrics['Accuracy']*100:.2f}%",
                        "Precision": f"{metrics['Precision']:.4f}",
                        "Recall": f"{metrics['Recall']:.4f}",
                        "F1": f"{metrics['F1']:.4f}",
                        "AUC": f"{metrics['AUC']:.4f}",
                        "TrainTime(s)": f"{elapsed:.1f}"
                    })

    # 输出结果并在屏幕上展示部分
    res_df = pd.DataFrame(all_final_results)
    
    print("\n" + "=" * 80)
    print(" 报告生成完成！")
    print("=" * 80)
    
    # 按照数据范围和评估等级分别保存文件，防止看花眼
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    files_created = []
    
    for scope in ["全部强度 (All Intensities)", "仅过滤强度 (Filtered 40/60/Neutral)"]:
        for lvl in ["Subject-Level", "Trial-Level"]:
            sub_df = res_df[(res_df["Data_Scope"] == scope) & (res_df["Eval_Level"] == lvl)]
            
            sc = "AllIntensities" if "All" in scope else "FilteredIntensities"
            lv = "SubjLvl" if "Subject" in lvl else "TrLvl"
            
            filename = f"UltraBenchmark_{lv}_{sc}.xlsx"
            filepath = os.path.join(OUTPUT_DIR, filename)
            
            # 删除前两列不必要的内容以美化表格
            out_df = sub_df.drop(columns=["Data_Scope", "Eval_Level"])
            out_df.to_excel(filepath, index=False)
            files_created.append(filepath)
            
            print(f"\n➤ 截取预览: {lvl} x {scope}")
            print(out_df.to_string(index=False))

    print("\n✅ 所有四套交叉测试已经成功保存为独立的 Excel: ")
    for f in files_created:
        print(f"   - {f}")

if __name__ == "__main__":
    main()
