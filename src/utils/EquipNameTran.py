import json
import re
#
# # 定义JSON配置加载器类
# class JsonConfigLoader:
#     # 初始化方法，接收设备ID作为参数
#     def __init__(self, equip_id: str):
#         # 存储传入的设备ID
#         self.equip_id = equip_id
#         # 初始化配置属性为None，表示尚未加载配置
#         self.config = None
#
#     # 从JSON文件加载配置的方法
#     def load_from_file(self, filepath: str) -> dict:
#         """从JSON文件加载并处理配置"""
#         # 以只读方式打开文件，指定UTF-8编码
#         with open(filepath, 'r', encoding='utf-8') as f:
#             # 使用json.load()方法读取文件内容并解析为Python字典
#             raw_config = json.load(f)
#
#         # 调用内部方法处理原始配置（替换占位符）
#         self.config = self._process_config(raw_config)
#         # 返回处理后的配置
#         return self.config
#
#     # 从Python字典加载配置的方法
#     def load_from_dict(self, config_dict: dict) -> dict:
#         """从字典加载并处理配置"""
#         # 调用内部方法处理传入的字典配置
#         self.config = self._process_config(config_dict)
#         # 返回处理后的配置
#         return self.config
#
#     # 处理配置的内部方法，主要用于替换占位符
#     def _process_config(self, config: dict) -> dict:
#         """处理配置中的占位符"""
#         # 调用递归替换方法处理整个配置字典
#         return self._recursive_replace(config)
#
#     # 递归替换占位符的核心方法
#     def _recursive_replace(self, data):
#         """递归替换所有占位符"""
#         # 检查数据类型是否为字典
#         if isinstance(data, dict):
#             # 如果是字典，对每个键值对进行处理
#             # 使用字典推导式创建新字典
#             # 对键调用_replace_in_key()方法替换占位符
#             # 对值递归调用_recursive_replace()方法
#             return {
#                 self._replace_in_key(key): self._recursive_replace(value)
#                 for key, value in data.items()
#             }
#         # 检查数据类型是否为列表
#         elif isinstance(data, list):
#             # 如果是列表，对每个元素递归调用_recursive_replace()方法
#             return [self._recursive_replace(item) for item in data]
#         # 检查数据类型是否为字符串
#         elif isinstance(data, str):
#             # 如果是字符串，调用_replace_in_value()方法替换占位符
#             return self._replace_in_value(data)
#         # 其他数据类型（如数字、布尔值、None等）
#         else:
#             # 直接返回原值，不需要处理
#             return data
#
#     # 替换键中占位符的方法
#     def _replace_in_key(self, key: str) -> str:
#         """替换键中的占位符"""
#         # 使用字符串的replace()方法，将{equip_ID}替换为实际的设备ID
#         return key.replace('{equip_ID}', self.equip_id)
#
#     # 替换字符串值中占位符的方法
#     def _replace_in_value(self, value: str) -> str:
#         """替换字符串值中的占位符"""
#         # 首先检查值是否为字符串类型
#         if isinstance(value, str) and '{equip_ID}' in value:
#             # 如果是字符串且包含占位符，则替换占位符
#             return value.replace('{equip_ID}', self.equip_id)
#         # 如果不是字符串或不包含占位符，直接返回原值
#         return value
#
#     # 保存处理后的配置到文件的方法
#     def save_to_file(self, filepath: str):
#         """保存处理后的配置到文件"""
#         # 检查是否已加载配置
#         if self.config is None:
#             # 如果未加载配置，抛出异常
#             raise ValueError("No configuration loaded")
#
#         # 以写入方式打开文件，指定UTF-8编码
#         with open(filepath, 'w', encoding='utf-8') as f:
#             # 使用json.dump()方法将配置字典写入文件
#             # indent=2: 设置缩进为2个空格，美化输出
#             # ensure_ascii=False: 允许非ASCII字符（如中文）原样输出
#             json.dump(self.config, f, indent=2, ensure_ascii=False)
#
#     # 通过点分隔的路径获取配置值的方法
#     def get(self, key_path: str, default=None):
#         """通过点分隔的路径获取配置值"""
#         # 检查是否已加载配置
#         if self.config is None:
#             # 如果未加载配置，返回默认值
#             return default
#
#         # 使用split()方法将路径字符串按点号分割为键列表
#         keys = key_path.split('.')
#         # 从根配置开始查找
#         value = self.config
#
#         # 遍历所有键，逐层查找
#         for key in keys:
#             # 检查当前值是否为字典且包含当前键
#             if isinstance(value, dict) and key in value:
#                 # 如果包含，进入下一层
#                 value = value[key]
#             else:
#                 # 如果不包含，返回默认值
#                 return default
#
#         # 成功找到所有键，返回最终值
#         return value


def replace_equip_id(s: str, equip_id) -> str:

    pattern = r'_\{eqid\}_'
    equip_id = f"{int(equip_id):03d}" # 自动转成3位字符串，不足补0
    new_s = re.sub(pattern, f'_{equip_id}_', s)
    return new_s

def replace_id2equip(s: str, equip_id) -> str:

    pattern = r'_{eqid}_'
    equip_id = fr"_{int(equip_id):03d}_" # 自动转成3位字符串，不足补0
    new_s = re.sub(equip_id,pattern , s)
    return new_s

"""
print(replace_equip_id('W3.CN.ZJ_CN_1_074_YC0149', 8)) # 输出 W3.CN.ZJ_CN_1_008_YC0149
如果你的测点是一个列表，直接套个列表推导式就行，一行搞定：
equip_ID = '008'
str_list = ['W3.CN.ZJ_CN_1_074_YC0149', 'W3.CN.ZJ_CN_1_001_YC0150', 'W3.CN.ZJ_CN_1_{equip_ID}_YC0151']
new_list = [replace_equip_id(s, equip_ID) for s in str_list]
"""


# loader = JsonConfigLoader(equip_id="E001")
# result = loader.load_from_dict(config_data)
