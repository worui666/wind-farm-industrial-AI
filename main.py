from src.utils.config_loader import load_config
from src.models.model_predict import predict_with_model
import time
from datetime import datetime, timedelta
from config.corr_dict import corr_dict
from src.utils.logging_config import setup_logger
from src.utils.accuracy_index import calculate_mae, calculate_rmse, calculate_smape
from config.name_mapping import name_mapping
# from concurrent.futures import ThreadPoolExecutor
from src.utils.EquipNameTran import replace_equip_id
import pandas as pd

def process_single_item(target_columns,equip, config,start_time,end_time, logger):
    """处理单个元素的函数，抽离出来方便并发调用"""

    # model_select_rule = corr_dict(path='config/model_select_rule_QY.json')
    # if not model_select_rule.get(i):
    #     logger.info(f"暂无参数{i}的规则，已跳过")
    #     return f"跳过: {i}"
    # if not corr_dict().get(i) and model_select_rule[i]!='threshold':
    #     logger.info(f"{i}测点暂无合适的检测方法，跳过")
    #     return f"跳过: {i}"


    # 设置时间范围为当前时间的前后2分钟（这里保持你原有的60分钟逻辑）


    query_params = {
        'start_time': start_time,
        'end_time': end_time,
        'goal_name': target_columns
    }

    # 执行预测
    pre_res = predict_with_model(config,equip, target_columns, query_params, logger)

    logger.info(f"{i}测点处理完成")
    return pre_res





# def process_col_list_concurrently(col_list, config, logger, max_workers=5):
#     """并发处理col_list中的所有元素"""
#     # 使用线程池并发执行
#     with ThreadPoolExecutor(max_workers=max_workers) as executor:
#         # 提交所有任务
#         futures = {executor.submit(process_single_item, i, config,start_time,end_time, logger): i for i in col_list}

if __name__ == "__main__":
    # main()
    # print(tuple(['W3.CN.ZJ_CN_1_074_GEAROILTEM']))
    while True:
        config = load_config('config/model_config.yaml')
        logger = setup_logger('src/utils/training.log')
        col_list = list(corr_dict(path='config/庆元_相关性字典.json').keys())
        moniter_time = config['monitor_time']
        data_acc = []
        for equip in range(1,16):
            # col_list = ['W3.QY.ZJ_QY_1_{eqid}_YC042','W3.QY.ZJ_QY_1_{eqid}_YC030']
            now = datetime.now()
            start_time = (now - timedelta(minutes=moniter_time)).strftime('%Y-%m-%d %H:%M:%S')
            end_time = now.strftime('%Y-%m-%d %H:%M:%S')
            print(len(col_list))

            for i in col_list:
                # i = 'W3.QY.ZJ_QY_1_{eqid}_YC042'
                # if i in ['W3.QY.ZJ_QY_1_{eqid}_YC042','W3.QY.ZJ_QY_1_{eqid}_YC030']:
                #     continue
                # col_name = replace_equip_id(i,equip)
                pre_res = process_single_item(i,equip, config, start_time, end_time, logger)


                # mae = calculate_mae(pre_res[1][2], pre_res[1][3])
                # rmse = calculate_rmse(pre_res[1][2], pre_res[1][3])
                # smape = calculate_smape(pre_res[1][2], pre_res[1][3])
                # cha_name = name_mapping(pre_res[1][5])
                # data_acc.append([equip,cha_name,  mae, rmse,smape])
        data_acc_total = pd.DataFrame(data_acc, columns=['场站','参数','mae','rmse','smape'])

        # data_acc_total.to_csv(r'D:\多模态工作资料\算法优化日志\FMS\准确率统计.csv',encoding='gbk')
            # process_col_list_concurrently(col_list, config, logger, max_workers=5)
        time.sleep(moniter_time*60)

