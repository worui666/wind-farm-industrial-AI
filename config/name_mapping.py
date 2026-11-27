
import pandas as pd
import os
def name_mapping(column):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # 构建映射文件的绝对路径
    mapping_file_path = os.path.join(current_dir, '点表映射.csv')

    name_mapping = pd.read_csv(mapping_file_path, encoding='gbk')
    try:
        name_tranform = name_mapping[name_mapping['数据名'] == column]['描述'].values[0]
    except:
        try:
            name_tranform = name_mapping[name_mapping['描述'] == column]['数据名'].values[0]
        except:
            print(f"无法找到编码: {column}")
            name_tranform = column  # 或者设置一个默认值
    return name_tranform