import pandas as pd
import numpy as np
def calculate_mae(y_true, y_pred):
    """计算MAE（平均绝对误差）"""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    return np.mean(np.abs(y_true - y_pred))

def calculate_rmse(y_true, y_pred):
    """计算RMSE（均方根误差）"""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    return np.sqrt(np.mean((y_true - y_pred) ** 2))

def calculate_smape(y_true, y_pred):
    """计算sMAPE（对称平均绝对百分比误差）"""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    numerator = 2 * np.abs(y_true - y_pred)
    denominator = np.abs(y_true) + np.abs(y_pred)
    # 避免分母为0（真实值和预测值都为0时，误差为0）
    denominator[denominator == 0] = 1e-8
    return np.mean(numerator / denominator) * 100