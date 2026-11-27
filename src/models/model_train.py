#训练模型用
from src.models.model_persistence import ModelSaver
from data_transform import data_select,remove_outliers_iqr
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error,mean_absolute_percentage_error,r2_score
from src.models.model_factory import ModelFactory
import src.alerts.residuals as alerts
from src.models.model_selector import ModelSelector
from datetime import datetime, timedelta
from src.visualization.plot_utils import Plotter
from src.utils.EquipNameTran import replace_equip_id
from config.corr_dict import corr_dict


def train_model(config, equip,target_column,logger=None):
    """训练模型并保存"""
    logger.info(f"开始训练{target_column}模型...")

    # 调用模型选择器，确定当前测点应使用的模型类型
    try:
        model_name = ModelSelector.select_model_type(target_column)

        logger.info(f"为测点 {target_column} 选择模型: {model_name}")
        model_params = config['model']['params'].get(model_name, {})
        model = ModelFactory.create_model(
            model_name=model_name,
            params=model_params
        )

    except Exception as e:
        logger.error(f"model_train模型选择部分出错{e}")
        raise

    try:
        now = datetime.now()
        start_time = (now - timedelta(days=10)).strftime('%Y-%m-%d %H:%M:%S')
        end_time = now.strftime('%Y-%m-%d %H:%M:%S')
        wind_turbine_state = config['thresh_para']['parameter']
        df = data_select(target_column,equip,start_time,end_time,logger=logger,extra_para=wind_turbine_state).reset_index(drop=True)

        windturbine = replace_equip_id(wind_turbine_state[0], equip)
        df = df[df[windturbine].isin([1,6])]#1运行、2检修、3故障、4待机、5离线、6限电
        data_corr_dict = corr_dict()
        X_char = list(data_corr_dict[target_column].keys())
        target_column = replace_equip_id(target_column,equip)
        df = remove_outliers_iqr(df,target_column,logger=logger)#这里是一次处理异常值
        y = df[target_column]
        # 先检查列名是否存在，再删除
        X = df[[replace_equip_id(s, equip) for s in X_char]]
        # cols_to_drop = []
        # if target_column in df.columns:
        #     cols_to_drop.append(target_column)
        # if  windturbine in df.columns:
        #     cols_to_drop.append(windturbine)
        # 批量删除（更高效，替代链式调用）
        # X = df.drop(cols_to_drop, axis=1)
        # print(cols_to_drop)
        # X = df.drop(target_column, axis=1).drop(wind_turbine_state,axis=1)

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
    except Exception as e:
        logger.error(f"model_train训练数据出错：{e}")
        raise
    try:
        model.fit(X_train, y_train)
    except Exception as e:
        logger.error(f"训练数据出现错误{e}")
        raise

    # 模型评估
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    logger.info(f"{target_column}测试集MSE: {mse}")
    mape = mean_absolute_percentage_error(y_test, y_pred)  # 新增计算MAPE
    logger.info(f"{target_column}测试集MAPE: {mape:.2%}")  # 以百分比形式输出
    r2 = r2_score(y_test, y_pred)
    logger.info(f"{target_column}测试集R2: {r2}")
    plotter = Plotter()

    out_path = f"figure\\{target_column}.png"
    plotter.plot_predictions(y_test,y_pred,output_path=out_path,target_column=target_column)
    print('验证图片已经输出')

    try:

        residuals = y_test - y_pred
        residuals_lower = alerts.statistical_threshold(residuals)[0]
        residuals_upper = alerts.statistical_threshold(residuals)[1]

    except Exception as e:
        logger.error(f"model_train训练残差记录出错{e}")
        raise
    # 保存特征重要性
    # if hasattr(model, 'feature_importances_'):
    #     importance = pd.Series(model.feature_importances_, index=X.columns)
    #     importance_path = config['data']['output_dir'] + f'{target_column}_特征重要性.csv'
    #     importance.to_csv(importance_path, encoding='gbk')
    #     logger.info(f"特征重要性已保存至: {importance_path}")

    # 可视化
    # plot_path = config['data']['output_dir'] + f'{target_column}_预测对比.png'
    # Plotter.plot_predictions(y_test, y_pred, plot_path, target_column)
    # logger.info(f"可视化结果已保存至: {plot_path}")

    # 保存模型
    try:
        model_path = ModelSaver.get_model_path_by_target(
            config['data']['model_list_dir'],
            target_column
        )
        ModelSaver.save_model([model,residuals_lower,residuals_upper,mape], model_path)
        logger.info(f"{target_column}模型已保存至: {model_path}")
    except Exception as e:
        logger.error(f"model_train模型保存出错{e}")



    return model, model_path

