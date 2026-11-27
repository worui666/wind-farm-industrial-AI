# -*- coding: UTF-8 -*-
"""
这个代码是从alarm_configs数据库中获取所有的报警配置文件，转换成DF供给后续报警输出。
"""
import pandas as pd
import pymysql
from pymysql import cursors
import logging
from API.vars import Misc,Text

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def get_db_connection():
    """获取数据库连接"""
    try:
        conn = pymysql.connect(**Misc.db_config)
        return conn
    except Exception as e:
        logger.error(f"get_sql_data数据库连接失败: {e}")
        return None


def fetch_contrast_configs():
    """从数据库读取alarm_configs表"""
    conn = get_db_connection()
    if not conn:
        return []
    try:
        cursor = conn.cursor(cursors.DictCursor)
        cursor.execute("SELECT * FROM alarm_configs")
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        df_config_first = pd.DataFrame(results)
        df_config = df_config_first.drop_duplicates(subset=['station', 'equipment_type', 'component_type',
                                                            'params_type', 'equipment_range', 'GN', 'ED'], keep='first')
        valid_stations = set(Text.station_unit_dict.keys())  # 从本地拿到需要分析的风电场
        df_filtered = df_config[df_config['station'].isin(valid_stations)] #从刚刚拿到的配置中筛选出所需要的风场的
        return df_filtered
    except Exception as e:
        logger.error(f"读取alarm_configs表失败: {e}")
        conn.close()
        return []
