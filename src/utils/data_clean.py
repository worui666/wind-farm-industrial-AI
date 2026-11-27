import numpy as np
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from scipy import stats
def clean_wind_power_data(df, wind_speed_col, power_col,
                          contamination=0.05, n_neighbors=20
                          , zscore_threshold=3):
    """
    对风速-功率曲线进行LOF异常值清洗
    参数:
    df: 包含风速和功率数据的DataFrame
    wind_speed_col: 风速列名
    power_col: 功率列名
    contamination: 异常值比例估计，默认5%
    n_neighbors: LOF算法中的邻居数量
    visual: 是否可视化结果
    zscore_threshold: Z-score异常值检测阈值
    返回:
    清洗后的DataFrame和异常值信息
    """
    # 复制数据，避免修改原始数据
    data = df[[wind_speed_col, power_col]].copy().dropna()

    # print(f"原始数据点数: {len(data)}")

    # 数据预处理
    # 1. 移除明显的异常值（功率为负或风速为负）
    data = data[(data[power_col] >= 0) & (data[wind_speed_col] >= 0)&(data[wind_speed_col] <= 1000)]
    # print(f"移除负值后数据点数: {len(data)}")

    # 2. 移除功率为0但风速较大的点（可能是停机状态）
    data = data[~((data[power_col] == 0) & (data[wind_speed_col] > 3))]
    # print(f"移除异常停机点后数据点数: {len(data)}")

    # 3. Z-score初步筛选
    z_scores = np.abs(stats.zscore(data[power_col]))
    data_prelim = data[z_scores < zscore_threshold].copy()
    # print(f"Z-score初步筛选后数据点数: {len(data_prelim)}")

    # 准备LOF数据
    X = data_prelim[[wind_speed_col, power_col]].values

    # 数据标准化
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 应用LOF算法
    lof = LocalOutlierFactor(n_neighbors=n_neighbors, contamination=contamination)
    outliers = lof.fit_predict(X_scaled)

    # 标记异常值（LOF返回1为正常，-1为异常）
    data_prelim['lof_outlier'] = outliers
    # data_prelim['lof_score'] = lof.negative_outlier_factor_

    # 提取正常数据
    normal_data = data_prelim[data_prelim['lof_outlier'] == 1]
    outlier_data = data_prelim[data_prelim['lof_outlier'] == -1]
    df_clean = df.copy()
    df_clean['is_outlier'] = False
    df_clean.loc[outlier_data.index, 'is_outlier'] = True

    # print(f"LOF检测出的异常值数量: {len(outlier_data)}")
    # print(f"最终正常数据点数: {len(normal_data)}")

    # # 可视化
    # if visual:
    #     plt.figure(figsize=(15, 5))
    #
    #     # 原始数据
    #     plt.subplot(1, 3, 1)
    #     plt.scatter(data[wind_speed_col], data[power_col], alpha=0.6, s=10)
    #     plt.title('原始数据')
    #     plt.xlabel('风速 (m/s)')
    #     plt.ylabel('功率 (kW)')
    #     plt.grid(True)
    #
    #     # Z-score筛选后
    #     plt.subplot(1, 3, 2)
    #     plt.scatter(data_prelim[wind_speed_col], data_prelim[power_col],
    #                 c=data_prelim['lof_outlier'], cmap='coolwarm_r', alpha=0.6, s=10)
    #     plt.title('LOF异常值检测结果\n(红色为异常值)')
    #     plt.xlabel('风速 (m/s)')
    #     plt.ylabel('功率 (kW)')
    #     plt.grid(True)
    #
    #     # 清洗后数据
    #     plt.subplot(1, 3, 3)
    #     plt.scatter(normal_data[wind_speed_col], normal_data[power_col],
    #                 alpha=0.6, s=10, color='blue')
    #     plt.title('清洗后数据')
    #     plt.xlabel('风速 (m/s)')
    #     plt.ylabel('功率 (kW)')
    #     plt.grid(True)
    #
    #     plt.tight_layout()
    #     # plt.show()
    #
    # # 合并回原始DataFrame
    # df_clean = df.copy()
    # # df_clean['is_outlier'] = False
    # # df_clean.loc[outlier_data.index, 'is_outlier'] = True

    return  df_clean[df_clean['is_outlier'] == False].drop('is_outlier', axis=1)