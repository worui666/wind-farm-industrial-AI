import json
def corr_dict(path = 'config/庆元_相关性字典.json'):
    # corr_dict = 'config/相关性字典_all.json'
    with open(path, "r", encoding="utf-8") as f:
        data_corr_dict = json.load(f)  # data 是一个字典或列表
    return data_corr_dict

# print(corr_dict())