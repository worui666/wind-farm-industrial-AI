# 模型工厂，后续增加
from sklearn.ensemble import RandomForestRegressor
# from autogluon.tabular import TabularPredictor
import pandas as pd
from sklearn.linear_model import LinearRegression
class ModelFactory:
    @staticmethod
    def create_model(model_name, params=None):
        if model_name == 'RandomForestRegressor':
            return RandomForestRegressor(**params)
        elif model_name == 'LinearRegression':
            return LinearRegression(**params)
        # elif model_name == 'AutoGluon':
        #     return TabularPredictor(label='target')
        else:
            raise ValueError(f"不支持的模型类型: {model_name}")