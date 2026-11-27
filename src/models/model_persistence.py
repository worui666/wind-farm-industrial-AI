#保存训练好的模型
import joblib
import os




class ModelSaver:
    @staticmethod
    def save_model(model, model_path):
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        joblib.dump(model, model_path)

    @staticmethod
    def get_model_path_by_target(output_dir, target_column):
        """根据测点名称生成模型保存路径"""
        model_dir = os.path.join(output_dir, "model_list")
        os.makedirs(model_dir, exist_ok=True)
        split_name = target_column.split("_")#W3.QY.ZJ_QY_1_001_YC069分成5份
        outp_name = split_name[0] + "_" + split_name[1]+"_"+split_name[2]+"_{eqid}_"+split_name[4]
        return os.path.join(model_dir, f"{outp_name}_model.pkl")

    @staticmethod
    def check_model_exists(output_dir, target_column):
        """检查指定测点的模型是否存在"""
        model_path = ModelSaver.get_model_path_by_target(output_dir, target_column)
        return os.path.exists(model_path)
    @staticmethod
    def load_model(model_path):
        if model_path is not None:
            return joblib.load(model_path)
        else:
            return ['model',0,1,0]