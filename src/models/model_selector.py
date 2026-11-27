from config.corr_dict import corr_dict

class ModelSelector:
    # model_select_rule = corr_dict(path='./config/model_select_rule.json')
    @staticmethod
    def select_model_type(target_column, model_select_rule = None):
        try:
            model_type = model_select_rule[target_column]
        except:
            model_type = 'RandomForestRegressor'
        return model_type
