import sys
import os
import time

sys.stdout.reconfigure(encoding='utf-8')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import LeaveOneOut
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_curve, auc, roc_auc_score
import warnings

warnings.filterwarnings('ignore')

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

def load_data():
    if os.path.exists(CSV_CACHE):
        return pd.read_csv(CSV_CACHE)
    else:
        df = pd.read_excel(FILE_PATH, engine='openpyxl')
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        df.to_csv(CSV_CACHE, index=False)
        return df

def get_roc_data_loo(model, X, y):
    loo = LeaveOneOut()
    y_true_all = []
    y_prob_all = []

    for train_index, test_index in loo.split(X):
        X_train, X_test = X[train_index], X[test_index]
        y_train, y_test = y[train_index], y[test_index]

        scaler = StandardScaler()
        X_train_s = scaler.fit_transform(X_train)
        X_test_s = scaler.transform(X_test)

        model.fit(X_train_s, y_train)
        
        if hasattr(model, "predict_proba"):
            y_prob_all.extend(model.predict_proba(X_test_s)[:, 1])
        else:
            y_prob_all.extend(model.decision_function(X_test_s))
            
        y_true_all.extend(y_test)

    fpr, tpr, _ = roc_curve(y_true_all, y_prob_all)
    roc_auc = auc(fpr, tpr)
    return fpr, tpr, roc_auc

def main():
    df = load_data()

    # 设置中文字体(避免乱码)
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial']
    plt.rcParams['axes.unicode_minus'] = False

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    axes = axes.flatten()

    models = {
        "Logistic Regression": LogisticRegression(C=0.1, class_weight='balanced', random_state=42),
        "SVM (Linear)": SVC(kernel='linear', C=0.1, class_weight='balanced', probability=True, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=3, min_samples_leaf=5, class_weight='balanced', random_state=42)
    }
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']

    for idx, (emotion, config) in enumerate(EMOTION_CONFIGS.items()):
        ax = axes[idx]
        
        prefix = config["condition_prefix"]
        features = config["features"]
        df_filtered = df[df[CONDITION_COLUMN].astype(str).str.startswith(prefix)].copy()
        required_cols = features + [TARGET_COLUMN, GROUP_COLUMN]
        analysis_df = df_filtered[required_cols].dropna()

        if len(analysis_df) > 0:
            subject_df = analysis_df.groupby([GROUP_COLUMN, TARGET_COLUMN])[features].mean().reset_index()
            X = subject_df[features].values
            y = subject_df[TARGET_COLUMN].values

            if len(X) >= 5:
                for color_idx, (name, model) in enumerate(models.items()):
                    fpr, tpr, roc_auc = get_roc_data_loo(model, X, y)
                    ax.plot(fpr, tpr, lw=2, color=colors[color_idx], 
                            label=f'{name} (AUC = {roc_auc:.2f})')

        ax.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random (AUC = 0.50)')
        ax.set_xlim([0.0, 1.0])
        ax.set_ylim([0.0, 1.05])
        ax.set_xlabel('False Positive Rate (FPR)')
        ax.set_ylabel('True Positive Rate (TPR)')
        ax.set_title(f'ROC Curve - {emotion} Condition\n(Subject-Level LOOCV)')
        ax.legend(loc="lower right")
        ax.grid(alpha=0.3)

    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, "SubjectLevel_ROC_Curves.png")
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"ROC Curves saved to: {output_path}")

if __name__ == "__main__":
    main()
