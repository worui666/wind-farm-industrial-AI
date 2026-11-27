from .OPAPI_36 import *
import pandas as pd
from API import vars


def sql_excute(past_time,now_time,data_columns_tuple, col_tuple=['GN', 'TM', 'AV']):
    con = Connect(vars.Misc.sis_host, vars.Misc.sis_port, vars.Misc.sis_timeout, vars.Misc.sis_user, vars.Misc.sis_pw)
    # con = Connect("172.23.252.103", 8200, 5000, "sis", "openplant")
    # data_sql = f"select GN,TM,AV from Archive where GN in {data_columns_tuple} AND TM between '{past_time}' and '{now_time}'"
    data_sql = f"select GN,TM,AV from Archive where mode='span' and interval='30s' and GN in {data_columns_tuple} AND TM between '{past_time}' and '{now_time}'"
    result_set = con.executeQuery(data_sql)
    data_dict = {i: [] for i in col_tuple}
    try:
        while result_set.Next():  # Next()执行一次，游标下移一行
            col_num = result_set.columnsNum  # 获取列个数
            for i in range(col_num):
                col_name = result_set.columnLabel(i)  # 获取第i列名字
                col_value = result_set.getValue(i)  # 获取第i列值
                data_dict[col_name].append(col_value)
    except Exception as e:
        # print('error:', e)
        print('数据接口报错:', e)
    finally:
        result_set.close()  # 释放内存
    con.close()  # 关闭连接，千万不要忘记！！
    # 进行单列数据的合并
    # data_all = pd.DataFrame(data_dict)
    data_all = pd.DataFrame(data_dict).drop_duplicates()
    data_all['TM'] = pd.to_datetime(data_all['TM'], format = r'%Y-%m-%d %H:%M:%S')
    data = data_all.pivot_table("AV", "TM","GN").ffill().bfill().sort_values(['TM'])
    # data_concat = pd.DataFrame()
    # data_concat['time'] = pd.date_range(past_time, now_time, freq='1s')
    # data_concat['time'] = pd.to_datetime(data_concat['time'], '%Y-%m-%d H:M:S')
    # for gn in data_all['GN'].unique():
    #     data_part = data_all[data_all['GN'] == gn][['TM', 'AV']]
    #     data_part.columns = ['time', 'AV']
    #     data_part = data_part.set_index('time')[['AV']]
    #     data_part.index = pd.to_datetime(data_part.index)
    #     data_part.columns = [gn]
    #     data_concat = pd.merge(data_concat, data_part, how='left', left_on=data_concat['time'],
    #                            right_on=data_part.index).drop(columns='key_0')
    # data_concat = data_concat.set_index('time')
    # data_concat = data_concat.resample('30s').mean().interpolate(method='linear')
    return data

if __name__ == '__main__':
    sql_excute(1,2,3)