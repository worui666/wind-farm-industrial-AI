#绘图
# src/visualization/plot_utils.py
import pandas as pd
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False
from config.name_mapping import name_mapping



class Plotter:
    @staticmethod
    def plot_predictions(y_true, y_pred, output_path=None, target_column="目标值"):
        plt.figure(figsize=[12, 6])
        result_df = pd.DataFrame({'真实值': y_true, '预测值': y_pred}, index=y_true.index)
        result_df.sort_index(inplace=True)

        result_df['真实值'].plot(color='green', label=f'{target_column}真实值')
        result_df['预测值'].plot(color='red', label=f'{target_column}预测值')
        plt.title(f'{name_mapping(target_column)}预测结果对比')
        plt.legend()

        if output_path:
            plt.savefig(output_path)
        plt.close()