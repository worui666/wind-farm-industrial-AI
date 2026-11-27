#使用已有的模型进行预测用

from src.models.model_persistence import ModelSaver
from src.prediction_service.predictor import Predictor
from src.models.model_train import train_model
from src.utils.alarm_manager import insert_alarms

import pandas as pd


def predict_with_model(config,equip, target_column, query_params=None,logger=None):
    """使用模型进行预测"""
    # 检查模型是否存在
    model_exists = ModelSaver.check_model_exists(
        config['data']['model_list_dir'],
        target_column
    )

    if not model_exists:
        logger.info(f"未找到{target_column}的模型，开始训练...")
        try:
            _, model_path = train_model(config, equip,target_column,logger=logger)
        except Exception as e:
            logger.error(f"model_predict.py{target_column}模型训练出错{e}")
            return None


    else:
        model_path = ModelSaver.get_model_path_by_target(
            config['data']['model_list_dir'],
            target_column
        )
        logger.info(f"模型加载完成")

    # 加载模型并预测

        predictor = Predictor(model_path, equip,target_column, logger=logger)
        predictions = predictor.predict(query_params)
        if len(predictions)>0:
        #画图分析标记，不在正式项目中


            import matplotlib.pyplot as plt
            plt.rcParams['font.sans-serif'] = ['SimHei']
            plt.rcParams['axes.unicode_minus'] = False
            from config.name_mapping import name_mapping



            # 创建2个子图（1行2列）
            fig, axes = plt.subplots(2, 2, figsize=(18, 12))
            ax1, ax2, ax3, ax4 = axes.flatten()

            # 绘制第0个预测值
            predictions[1][0].plot(ax=ax1, grid=True, title="风机预测误差", color="#1f77b4")
            ax1.set_xlabel("时间")
            ax1.set_ylabel("功率")

            # 绘制第1个预测值
            pd.Series(predictions[1][1]).plot(ax=ax2, grid=True, title="是否异常", color="#ff7f0e")
            ax2.set_xlabel("时间")
            ax2.set_ylabel("风速")

            # 绘制实际值和预测值，使用相同的纵坐标范围
            actual_values = predictions[1][2]
            predicted_values = predictions[1][3]
            
            # 计算实际值和预测值的最小值和最大值
            min_val = min(actual_values.min(), predicted_values.min())
            max_val = max(actual_values.max(), predicted_values.max())
            
            # 添加一些边距，使图形更美观
            margin = (max_val - min_val) * 0.1
            y_min = min_val - margin
            y_max = max_val + margin
            
            # 绘制实际值
            actual_values.plot(ax=ax3, grid=True, title="实际值", color="#ff7f0e")
            ax3.set_xlabel("时间")
            ax3.set_ylabel("值")
            ax3.set_ylim(y_min, y_max)
            
            # 绘制预测值
            pd.Series(predicted_values).plot(ax=ax4, grid=True, title="预测值", color="#2ca02c")
            ax4.set_xlabel("时间")
            ax4.set_ylabel("值")
            ax4.set_ylim(y_min, y_max)

            plt.tight_layout()
            # plt.show()  # 一次显示4张图
            plt.savefig(fr'D:\多模态工作资料\算法资料\SCADA-FMS\figure\alert_res\{name_mapping(predictions[1][5])}-{round(predictions[1][4],4)}.png')
            print(f"输出{target_column}图片")
        #画图分析标记，不在正式项目中
        # if predictions is not None:
            insert_alarms(predictions[0])
            logger.info(f"插入 {len(predictions[0])} 条预测报警记录")





        return predictions