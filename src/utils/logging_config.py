#日志配置
import logging
import os


def setup_logger(log_file=None):
    logger = logging.getLogger(__name__)

    # 如果logger已有处理器，直接返回避免重复添加
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # 控制台输出
    ch = logging.StreamHandler()
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # 文件输出
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        fh = logging.FileHandler(log_file, encoding='utf-8')
        fh.setFormatter(formatter)
        logger.addHandler(fh)

    return logger

#
# import logging
# import os
# from logging.handlers import RotatingFileHandler
#
#
# def setup_logger(log_file=None, console_level=logging.INFO, file_level=logging.DEBUG):
#     """
#     创建配置灵活的logger
#
#     参数:
#         log_file (str): 日志文件路径，None表示不写入文件
#         console_level: 控制台日志级别 (默认INFO)
#         file_level: 文件日志级别 (默认DEBUG)
#     """
#     # 使用固定名称确保全局统一logger
#     logger = logging.getLogger('app_logger')
#
#     # 避免重复配置
#     if logger.handlers:
#         return logger
#
#     # 设置最宽松的根级别（实际级别由各handler控制）
#     logger.setLevel(logging.DEBUG)
#
#     formatter = logging.Formatter(
#         '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
#         datefmt='%Y-%m-%d %H:%M:%S'
#     )
#
#     # 控制台处理器 (默认INFO级别)
#     ch = logging.StreamHandler()
#     ch.setLevel(console_level)
#     ch.setFormatter(formatter)
#     logger.addHandler(ch)
#
#     # 文件处理器 (默认DEBUG级别)
#     if log_file:
#         os.makedirs(os.path.dirname(log_file), exist_ok=True)
#         fh = RotatingFileHandler(
#             log_file,
#             maxBytes=10 * 1024 * 1024,  # 10MB
#             backupCount=5,
#             encoding='utf-8'
#         )
#         fh.setLevel(file_level)
#         fh.setFormatter(formatter)
#         logger.addHandler(fh)
#
#     return logger