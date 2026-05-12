# 表情模仿研究 - 机器学习分析

## 项目概述

本项目旨在通过机器学习方法分析面部表情模仿数据，探索面部动作单元（Action Units, AU）特征与个体共情能力之间的关系。项目采用多种机器学习算法进行分类任务，预测个体的共情组别。

## 数据来源

- 原始数据：`E:\表情模仿2\多维特征提取\All_Trials_MultiDim_Features1.xlsx`
- 包含面部动作单元（AU）、眼部特征等多维度特征
- 标签变量：`Empathy_Group`（共情组别）
- 分组变量：`Subject`（被试编号）
- 条件变量：`condition`（情绪条件）

## 主要特征

### 面部动作单元特征
- AU06_r_Slope: AU06斜率
- AU06_r_TimeToPeak: AU06峰值时间
- AU04_r_TimeToPeak: AU04峰值时间
- AU15_r_Slope: AU15斜率
- 等等

### 眼部特征
- EAR_Peak: 眼睑距离比率峰值
- EAR_Slope: 眼睑距离比率斜率
- Eye_Opening_Degree_Peak: 眼部开度峰值
- Eyelid_Distance_Slope: 眼睑距离斜率

## 分析方法

### 交叉验证策略
- **LOSO-CV (Leave-One-Subject-Out Cross-Validation)**: 留一被试交叉验证
- **LOOCV (Leave-One-Out Cross-Validation)**: 留一交叉验证
- 按被试分层确保模型泛化能力评估的可靠性

### 模型类型
- 逻辑回归 (Logistic Regression)
- 支持向量机 (SVM with Linear Kernel)
- 随机森林 (Random Forest)

### 评估指标
- 准确率 (Accuracy)
- 精确率 (Precision)
- 召回率 (Recall)
- F1分数 (F1 Score)
- AUC值 (Area Under Curve)

## 脚本功能

### 主要脚本
- `run_ml.py`: 试次水平的LOSO-CV机器学习分析
- `run_ml_emotion_specific.py`: 情绪特异性分析
- `run_ml_emotion_specific_subject_level.py`: 被试水平的情绪特异性分析
- `run_ml_ultra_benchmark.py`: 超基准测试分析
- `plot_roc.py`: ROC曲线绘制
- `check_data.py`: 数据检查工具

### 输出结果
- 各种分析的结果Excel文件
- ROC曲线图
- 不同过滤条件下的性能比较

## 特殊分析

### 情绪特异性分析
针对不同情绪（快乐、悲伤、恐惧等）分别建立模型，探索不同情绪条件下共情能力的表达差异。

### 被试水平分析
将每个被试的所有试次聚合，进行被试水平的分类分析。

### 特征筛选
包含多种特征筛选策略，如基于AU强度的过滤等。

## 使用说明

1. 确保原始数据文件路径正确
2. 安装所需依赖库：
   ```bash
   pip install -r requirements.txt
   ```
3. 运行相应的分析脚本

## 结果文件

- `LOSO_CV_Results.xlsx`: 试次水平LOSO-CV结果
- `LOOCV_SubjectLevel_EmotionSpecific_Results.xlsx`: 被试水平情绪特异性结果
- `SubjectLevel_ROC_Curves.png`: 被试水平ROC曲线图
- 其他特定分析结果文件

## 项目结构

```
├── README.md                 # 项目说明文档
├── requirements.txt          # Python依赖列表
├── run_ml.py                # 试次水平LOSO-CV分析
├── run_ml_emotion_specific.py # 情绪特异性分析
├── run_ml_emotion_specific_subject_level.py # 被试水平情绪特异性分析
├── run_ml_ultra_benchmark.py # 超基准测试分析
├── run_ml_filtered.py       # 过滤后数据的分析
├── run_ml_new_features_trial_level.py # 新特征试次水平分析
├── plot_roc.py              # ROC曲线绘制
├── check_data.py            # 数据检查工具
├── data_cache.csv           # 数据缓存文件
├── data_cache_17AU.csv     # 17AU数据缓存文件
├── *.xlsx                   # 各种分析结果文件
└── SubjectLevel_ROC_Curves.png # ROC曲线图
```

## 技术特点

- 数据缓存机制：自动将Excel转换为CSV缓存以提高加载速度
- 多模型比较：同时评估多种机器学习算法性能
- 详细性能评估：提供多种评估指标和统计信息
- 情绪特异性分析：针对不同情绪条件分别建模
- 可视化支持：包含ROC曲线等可视化分析