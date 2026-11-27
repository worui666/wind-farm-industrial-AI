import pymysql


class Misc:
    # 连接sis数据库参数
    sis_host = '172.23.252.103'
    sis_port = 8200
    sis_timeout = 60
    sis_user = 'sis'
    sis_pw = 'openplant'

    # 本地数据库配置
    db_config = {
        'host': '192.168.2.106',
        'user': 'root',
        'password': '123456',
        'port': 3307,
        'db': 'supervisory_monitoring'
    }
    # db_config = {
    #     'host': '172.23.252.176',
    #     'user': 'root',
    #     'password': '123456',
    #     'port': 3306,
    #     'db': 'supervisory_monitoring'
    # }



def get_filtered_factory_counts_sql(db_config):
    """
    简洁版本的场站查询函数
    """
    # 默认字典
    default_dict = {
        "双苗尖风电场": 20,

    }
    return default_dict


class Text:
    # 场站机组数字典
    station_unit_dict = get_filtered_factory_counts_sql(Misc.db_config)

