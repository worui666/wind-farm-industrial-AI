# import pandas as pd
import os

import numpy as np

import json

def calculate_residuals(y_true, y_pred):
    """计算基础残差"""
    residuals = y_true - y_pred
    return residuals



def statistical_threshold(residuals):
    """使用3σ原则检测异常"""
    # 计算全局统计量
    mean = residuals.mean()
    std = residuals.std()

    # 设置动态阈值（3倍标准差）
    upper_bound = mean + 3 * std
    lower_bound = mean - 3 * std
    return lower_bound, upper_bound



def judge_residuals(residuals, upper_bound, lower_bound):
    """
    根据残差与对称边界的距离计算异常程度
    参数:
        residuals -- 带时间标签的残差数据 (Pandas Series/NumPy array)
        upper_bound -- 正残差上限 (如 2.0)
        lower_bound -- 负残差下限 (如 -2.0，应与上限绝对值相近)
    返回:
        带原始时间标签的异常程度序列 (0=正常，>0表示异常程度，保留2位小数)
        计算规则:
        - 在 [lower_bound, upper_bound] 范围内：0
        - 超出边界：
          - 1 + (超出量/边界绝对值) → 线性增长
          - 最大不超过3.0
    """
    boundary_abs = abs(upper_bound)  # 边界基准值
    boundary_abs_lower = abs(lower_bound)
    # 计算异常程度
    anomaly_score = np.zeros_like(residuals)

    # 上界异常计算 (残差 > upper_bound)
    upper_mask = residuals > upper_bound
    upper_excess = residuals[upper_mask] - upper_bound
    anomaly_score[upper_mask] = np.minimum(1 + upper_excess / boundary_abs, 3.0)

    # 下界异常计算 (残差 < lower_bound)
    lower_mask = residuals < lower_bound
    lower_excess = lower_bound - residuals[lower_mask]
    anomaly_score[lower_mask] = np.minimum(1 + lower_excess / boundary_abs_lower, 3.0)

    # 格式处理
    # if hasattr(residuals, 'index'):  # Pandas Series
    #     return pd.Series(np.round(anomaly_score, 2), index=residuals.index)
    return np.round(anomaly_score, 2).tolist()



def ensure_jsonl_exists(filepath,logger):
    """确保 JSONL 文件存在，如果不存在则创建空文件"""
    if not os.path.exists(filepath):
        with open(filepath, 'a', encoding='utf-8') as f:
            logger.info(f"创建{filepath}告警文件")
            pass  # 创建空文件

def append_to_jsonl(filepath, new_data):
    """向 JSONL 文件追加新数据"""
    with open(filepath, 'a', encoding='utf-8') as f:
        # f.write(json.dumps(new_data.to_json(orient='index')) + '\n')
        f.write(json.dumps(new_data) + '\n')



# def judge_thresholds(
#         col_name: str,
#         data: pd.Series
# ):
# # ) -> pd.Series:
#     thresholds = corr_dict('config/fixed_threshold.json')
#     # print(data)
#     # thresholds = {'W3.CN.ZJ_CN_1_074_AMBWINDSPEED': {       "name": "F01塔底控制柜内左侧温度",
#     #     "warning": (2, 50),  # 小于0或大于50
#     #     "alarm": (1, 55),      # 小于-3或大于55
#     #     "fault": (-15, 60)   }}
#     # 获取参数配置
#     if col_name not in thresholds.keys():
#         return ['normal'] * len(data)
#
#     param_config = thresholds.get(col_name, {})
#     # print('param_config', param_config)
#
#     results = []
#
#     # 检查每个数据点
#     for data_element in data:
#         result = ('normal','normal')  # 默认结果
#         # 检查各级阈值（按优先级顺序）
#         for level in ['fault', 'alarm', 'warning']:
#             if level not in param_config:
#                 continue
#
#             min_val, max_val = param_config[level]
#
#             if min_val is not None and data_element < min_val:
#                 result = (level,'low')
#                 break  # 找到最高优先级的违规就停止检查
#             elif max_val is not None and data_element > max_val:
#                 result = (level,'high')
#                 break  # 找到最高优先级的违规就停止检查
#
#         results.append(result)
#
#     # 返回与输入数据具有相同索引的Series
#     return results#pd.Series(results)#, index=data.index)
