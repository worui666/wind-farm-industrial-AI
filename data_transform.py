#数据处理代码
import pandas as pd
from config.corr_dict import corr_dict
from API.sql_excute import sql_excute
import logging
from src.utils.EquipNameTran import replace_equip_id
from glob import glob

def train_col(goal_name,equip_ID,extra_para = None):
    data_corr_dict = corr_dict()
    if extra_para is not None:
        col_name = list(data_corr_dict[goal_name].keys())+list([goal_name])+list(extra_para)
    else:
        col_name = list(data_corr_dict[goal_name].keys())+list([goal_name])
    new_list = [replace_equip_id(s, equip_ID) for s in col_name]
    return new_list
def replace_turbine_id_out_param(param_name: str, turbine_id: int) -> str:

    try:
        # 将风机编号补零到3位（0→000，19→019，100→100）
        new_turbine_id = f"{turbine_id:03d}"
        # 替换参数名中的"_新编号_"为"_001_"（精准匹配默认编号段）
        updated_param = param_name.replace(f"_{new_turbine_id}_","_001_",)

        return updated_param
    except Exception as e:
        print(e)
        raise


def data_select(goal_name,equip, time1=None, time2=None,is_train = True,logger =None,extra_para=None):
    # logger = logging.getLogger(__name__)
    try:
        if is_train:
            # 训练数据处理逻辑
            logger.info("""现在正在使用本地数据进行训练和拟合！！！！
                    请将data_transform.py中data_select函数的is_train参数改为False
                    """)
            try:
                col_name = train_col(goal_name,equip,extra_para=extra_para)
                col_name = list(set(col_name))
            except:
                col_name = replace_equip_id(goal_name,equip)
                col_name = list(set(col_name))

            #这里是本地测试阈值的时候读取的模拟数据数据

            path_list = fr'D:\多模态工作资料\算法资料\SCADA数据n对n建模\data_storage\data_v8\庆元{equip:02d}号风机测试用1101-1217v8.csv'

            data_i = pd.read_csv(path_list, index_col=0)[col_name].ffill().bfill()#.sort_values(['TM'])
            df = data_i
            """这里是使用很多个数据拼接起来做训练用的"""
            # path_list = glob(r'D:\多模态工作资料\算法资料\SCADA数据n对n建模\data_storage\data_v8/*.csv')
            # model_data = []
            # for i in path_list:
            #     turbine_id = i.split('\\')[-1][2:4]
            #     data_i = pd.read_csv(i, index_col=0)#[col_name]
            #     new_001_name = []
            #     for i_name in data_i.columns:
            #         new_001_name.append(replace_turbine_id_out_param(i_name, int(turbine_id)))
            #     data_i.columns = new_001_name
            #     print(turbine_id,i)
            #     data_i_2 = data_i[col_name]
            #     model_data.append(data_i_2)
            #
            # # print('开始处理数据')
            # df = pd.concat(model_data)[col_name]
            # file_path = r'config\庆元1号风机筛选后数据.csv'
            # df = pd.read_csv(file_path, index_col=0, encoding="gbk")[col_name]
            #￥￥￥$$上面是拼接多个数据做训练的
            logger.info(f"训练数据处理完成，目标: {goal_name}")
            return df
        else:
            # 预测数据处理逻辑
            if not time1 or not time2:
                raise ValueError("预测模式下必须提供time1和time2参数")
            try:
                try:
                    col_name = train_col(goal_name, equip, extra_para=extra_para)
                    col_name = list(set(col_name))
                except:
                    col_name = replace_equip_id(goal_name, equip)
                    col_name = list(set(col_name))
                # a=tuple(col_name)
                data = sql_excute(time1, time2, tuple(col_name))[col_name]
                # data = data[train_col(goal_name)]
                logger.info(f"{goal_name}数据抽取完成，时间范围: {time1} 至 {time2}")
                return data
            except Exception as e:
                logger.error(f"数据抽取出错:{e}")
                raise
            # data = data.interpolate(method='linear')



    except Exception as e:
        logger.error(f"数据处理失败: {str(e)}", exc_info=True)
        raise  # 可选：重新抛出异常，让上层调用者处理


def remove_outliers_iqr(df, columns, k=1.5,logger=None):
    """
    使用IQR方法删除指定列的异常值

    参数:
        df: 原始DataFrame
        columns: 需要处理的列名列表
        k: IQR乘数 (默认1.5)

    返回:
        清理后的DataFrame
    """
    df_clean = df.copy()
    col = columns
    q1 = df_clean[col].quantile(0.25)
    q3 = df_clean[col].quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - k * iqr
    upper_bound = q3 + k * iqr

    # 保留在边界内的数据
    df_clean = df_clean[(df_clean[col] >= lower_bound) &
                        (df_clean[col] <= upper_bound)]
    logger.info(f"{col}完成一次数据清洗")
    return df_clean

