# -*- coding: UTF-8 -*-
"""
Project -> File: 杭州e监 -> alarm_manager
Author: WL
Date: 2025/9/11 15:28
Desc:
"""
from pymysql import cursors
from typing import List, Dict, Any
import logging
import requests
# from datetime import datetime, timedelta
import datetime as dt
from src.utils.get_sql_data import get_db_connection


# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# def merge_alarms(alarms):
#     """报警合并功能
#     根据alarm_config_id、station、alarm_level、equipment_type、equipment_num、GN
#     判断是否为同一个点、同一个报警类型进行报警信息的合并
#     """
#     alarms = alarm_filter.process_alarms(alarms)
#     if not alarms:
#         return alarms
#
#     conn = get_db_connection()
#     if not conn:
#         return alarms
#     try:
#         cursor = conn.cursor(cursors.DictCursor)
#
#         for alarm in alarms:
#             # 获取报警的数据时间
#             data_time_str = alarm.get('data_time')
#             if not data_time_str:
#                 logger.warning(f"报警缺少数据时间: {alarm}")
#                 continue
#
#             data_time = dt.datetime.strptime(data_time_str, '%Y-%m-%d %H:%M:%S')
#
#             # 构建查询条件
#             conditions = {
#                 'alarm_config_id': alarm['alarm_config_id'],
#                 'station': alarm['station'],
#                 # 'alarm_level': alarm['alarm_level'],
#                 'alarm_type': alarm['alarm_type'],
#                 'equipment_type': alarm['equipment_type'],
#                 'equipment_num': alarm['equipment_num'],
#                 'GN': alarm['GN'],
#                 'deal_status': alarm['deal_status']
#             }
#
#             # 构建查询语句 - 增加deal_status字段查询
#             columns = ', '.join(['id', 'start_time', 'end_time', 'duration', 'create_time', 'deal_status'])
#             where_clause = ' AND '.join([f"{k} = %s" for k in conditions.keys()])
#             query = f"SELECT {columns} FROM alarm WHERE {where_clause} ORDER BY end_time DESC LIMIT 1"
#
#             # 执行查询
#             cursor.execute(query, tuple(conditions.values()))
#             last_alarm = cursor.fetchone()
#
#             if last_alarm:
#                 # 计算时间差（使用数据时间）
#                 last_end_time = last_alarm['end_time']
#                 time_diff = data_time - last_end_time
#                 if time_diff.total_seconds() == 0:
#                     alarm['processed'] = True
#                     continue
#                 if time_diff.total_seconds() <= Alarm.alarm_durtion and time_diff.total_seconds() > 0:  # 15分钟
#                     # 更新现有报警
#                     update_data = {
#                         'end_time': data_time,
#                         'alarm_level': alarm['alarm_level'],
#                         'duration': (data_time - last_alarm['start_time']).total_seconds(),
#                         'create_time': dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
#                         'description': alarm['description'],
#                         'trend_times': alarm['trend_times']
#                     }
#
#                     set_clause = ', '.join([f"{k} = %s" for k in update_data.keys()])
#                     update_query = f"UPDATE alarm SET {set_clause} WHERE id = %s"
#
#                     # 执行更新
#                     cursor.execute(update_query, tuple(update_data.values()) + (last_alarm['id'],))
#                     alarm['processed'] = True
#                     logger.info(f"更新报警记录 ID: {last_alarm['id']}, 结束时间: {data_time}")
#                 else:
#                     # 超过15分钟，检查并更新已存在报警的deal_status
#                     if last_alarm.get('deal_status') == 0:
#                         # 将未处理的报警标记为已处理
#                         update_deal_status_query = "UPDATE alarm SET deal_status = 1 WHERE id = %s"
#                         cursor.execute(update_deal_status_query, (last_alarm['id'],))
#                         logger.info(f"更新报警处理状态 ID: {last_alarm['id']}, deal_status: 0 -> 1")
#
#                     # 创建新报警
#                     _init_new_alarm(alarm, data_time)
#             else:
#                 # 没有找到现有报警，创建新报警
#                 _init_new_alarm(alarm, data_time)
#
#         conn.commit()
#     except Exception as e:
#         logger.error(f"报警合并失败: {e}")
#         conn.rollback()
#         # 出错时，将所有报警标记为未处理，直接插入
#         for alarm in alarms:
#             if 'processed' not in alarm:
#                 data_time_str = alarm.get('data_time')
#                 data_time = dt.datetime.strptime(data_time_str, '%Y-%m-%d %H:%M:%S') if data_time_str else dt.datetime.now()
#                 _init_new_alarm(alarm, data_time)
#     finally:
#         cursor.close()
#         conn.close()
#     filna_alarm = [alarm for alarm in alarms if not alarm.get('processed', False)]
#     # insert_alarm = [item for item in filna_alarm if item not in del_alarm]
#     return filna_alarm

def insert_alarms(alarms: List[Dict[str, Any]]):
    """将报警信息插入到数据库 - 动态构建字段"""
    if not alarms:
        return

    conn = get_db_connection()
    if not conn:
        return

    try:
        cursor = conn.cursor()

        # 过滤掉2天内已经告过警的测点
        filtered_alarms = []
        for alarm in alarms:
            gn = alarm.get('GN')
            if not gn:
                continue
            
            # 计算2天前的时间
            two_days_ago = dt.datetime.now() - dt.timedelta(days=2)
            two_days_ago_str = two_days_ago.strftime('%Y-%m-%d %H:%M:%S')
            
            # 查询该测点在2天内是否已经告过警
            check_query = """
                SELECT COUNT(*) FROM alarm 
                WHERE GN = %s AND create_time >= %s
            """
            cursor.execute(check_query, (gn, two_days_ago_str))
            count = cursor.fetchone()[0]
            
            if count == 0:
                # 该测点在2天内没有告过警，添加到过滤后的列表
                filtered_alarms.append(alarm)
            else:
                logger.info(f"测点 {gn} 在2天内已经告过警，此次告警不插入")

        if not filtered_alarms:
            logger.info("没有需要插入的告警记录")
            return

        # 第一次遍历，收集所有filtered_alarms中都有的字段
        all_keys = set()
        for alarm in filtered_alarms:
            all_keys.update(alarm.keys())

        # 确保必填字段存在（可以根据需要调整）
        required_fields = {'alarm_config_id', 'GN', 'station', 'create_time'}
        missing_fields = required_fields - all_keys

        if missing_fields:
            logger.error(f"缺少必填字段: {missing_fields}")
            return

        # 构建列名列表（按字母顺序排序，可选）
        columns = sorted(all_keys)

        # 构建INSERT语句
        columns_str = ', '.join(columns)
        placeholders = ', '.join(['%s'] * len(columns))
        insert_query = f"INSERT INTO alarm ({columns_str}) VALUES ({placeholders})"

        # 准备数据
        values_list = []
        for alarm in filtered_alarms:
            # 确保每个alarm都有所有列对应的值，没有则为None
            values = [alarm.get(col, None) for col in columns]
            values_list.append(values)

        # 执行批量插入
        cursor.executemany(insert_query, values_list)
        logger.info(f"成功插入 {len(filtered_alarms)} 条报警记录")
        conn.commit()
        
        # 报警数据更新之后调用API接口
        if filtered_alarms:
            try:
                api_url = "http://192.168.2.199:8092/alarm/markImportantAlarms"
                response = requests.post(api_url, timeout=10)
                if response.status_code == 200:
                    logger.info(f"调用API接口成功: {api_url}")
                else:
                    logger.warning(f"调用API接口失败，状态码: {response.status_code}")
            except Exception as e:
                logger.error(f"调用API接口异常: {e}")

    except Exception as e:
        logger.error(f"插入报警记录失败: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()


def _init_new_alarm(alarm, data_time):
    """初始化新报警基础信息"""
    alarm.update({
        'start_time': data_time.strftime('%Y-%m-%d %H:%M:%S'),
        'end_time': data_time.strftime('%Y-%m-%d %H:%M:%S'),
        # 'duration': 0,
        'create_time': dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'deal_status': 0  # 默认未处理
    })