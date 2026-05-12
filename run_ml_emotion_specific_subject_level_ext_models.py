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
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.cross_decomposition import PLSRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import warnings

warnings.filterwarnings('ignore')

class PLSDAWrapper:
    def __init__(self, n_components=2):
        self.n_components = n_components
        self.pls = PLSRegression(n_components=n_components)
        
    def fit(self, X, y):
        # 确保组件数不会超过特征数量
        actual_components = min(self.n_components, X.shape[1])
        self.pls = PLSRegression(n_components=actual_components)
        self.pls.fit(X, y)
        
    def predict(self, X):
        preds = self.pls.predict(X)
        return (preds.flatten() > 0.5).astype(int)
        
    def decision_function(self, X):
        preds = self.pls.predict(X).flatten()
        return preds

# ================= 配置区 =================
FILE_PATH = r"E:\表情模仿2\多维特征提取\All_Trials_MultiDim_Features1.xlsx"
CSV_CACHE = r"D:\表情模仿2机器\data_cache.csv"
OUTPUT_DIR = r"D:\表情模仿2机器"

TARGET_COLUMN = 'Empathy_Group'
GROUP_COLUMN = 'Subject'
CONDITION_COLUMN = 'condition'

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
    if os.path.exists(CSV_CACHE):
        return pd.read_csv(CSV_CACHE)
    else:
        df = pd.read_excel(FILE_PATH, engine='openpyxl')
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        df.to_csv(CSV_CACHE, index=False)
        return df

def evaluate_model_loo(model, X, y):
    loo = LeaveOneOut()
    y_true_all = []
    y_pred_all = []
    y_prob_all = []

    for train_index, test_index in loo.split(X):
        X_train, X_test = X[train_index], X[test_index]
        y_train, y_test = y[train_index], y[test_index]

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
    print("=" * 80)
    print("  Subject-Level Emotion-Specific ML + Expanded Models (LOO-CV)")
    print("=" * 80)
    
    df = load_data()
    all_results = []

    for emotion, config in EMOTION_CONFIGS.items():
        print("*" * 60)
        print(f" 训练情感条件: {emotion}")
        print("*" * 60)
        
        prefix = config["condition_prefix"]
        features = config["features"]
        
        df_filtered = df[df[CONDITION_COLUMN].astype(str).str.startswith(prefix)].copy()
        
        required_cols = features + [TARGET_COLUMN, GROUP_COLUMN]
        missing_cols = [col for col in required_cols if col not in df_filtered.columns]
        if missing_cols:
            print(f"  ❌ 缺失列, 跳过此情感。")
            continue
            
        analysis_df = df_filtered[required_cols].dropna()
        if len(analysis_df) == 0:
            continue

        subject_df = analysis_df.groupby([GROUP_COLUMN, TARGET_COLUMN])[features].mean().reset_index()

        X = subject_df[features].values
        y = subject_df[TARGET_COLUMN].values
        
        num_subjects = len(X)
        if num_subjects < 5:
            continue

        models = {
            "Logistic Regression": LogisticRegression(C=0.1, class_weight='balanced', random_state=42),
            "SVM (Linear)": SVC(kernel='linear', C=0.1, class_weight='balanced', probability=True, random_state=42),
            "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=3, min_samples_leaf=5, class_weight='balanced', random_state=42),
            "LDA": LinearDiscriminantAnalysis(),
            "Elastic-Net LR": LogisticRegression(penalty='elasticnet', solver='saga', l1_ratio=0.5, class_weight='balanced', random_state=42, max_iter=2000),
            "Naive Bayes": GaussianNB(),
            "KNN": KNeighborsClassifier(n_neighbors=5),
            "PLS-DA": PLSDAWrapper(n_components=2)
        }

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

    df_res = pd.DataFrame(all_results)
    
    # Sort for display
    print(df_res.to_string(index=False))

    output_path = os.path.join(OUTPUT_DIR, "LOOCV_SubjectLevel_ExpandedModels_Results.xlsx")
    df_res.to_excel(output_path, index=False)
    print(f"\n全部结果已保存至: {output_path}")

if __name__ == "__main__":
    main()
