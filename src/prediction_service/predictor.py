from src.models.model_persistence import ModelSaver
from data_transform import data_select
import src.alerts.residuals as alerts
from src.utils.EquipNameTran import replace_equip_id
from src.utils.get_sql_data import *
from datetime import datetime
from src.utils.config_loader import load_config
import re
from src.utils.data_clean import clean_wind_power_data


class Predictor:
    def __init__(self, model_path, equip,target_column,logger):  # 新增target_column参数
        self.model = ModelSaver.load_model(model_path)[0]  # 加载预训练模型
        self.residuals_lower = ModelSaver.load_model(model_path)[1]
        self.residuals_upper = ModelSaver.load_model(model_path)[2]
        self.target_column = target_column  # 保存测点名称，供后续方法使用
        self.logger = logger
        self.equip = equip

        shutdown_flag = load_config('config/model_config.yaml')
        self.shutdown_flag = shutdown_flag['thresh_para']['parameter']
        self.alarm_thresh = shutdown_flag['alarm_thresh']

    def replace_id2_equip(self,s: str, equip_id) -> str:

        pattern = r'_001_'
        equip_id = fr"_{int(equip_id):03d}_"  # 自动转成3位字符串，不足补0
        new_s = re.sub(equip_id, pattern, s)
        return new_s

    def preprocess_data(self, df):
        """数据预处理（使用初始化时保存的target_column）"""
        # 直接使用self.target_column，无需在调用时重复传递
        if self.target_column and self.target_column in df.columns:
            df = df.drop(self.target_column, axis=1)
        return df

    def predict(self,query_params):
        """完整预测流程：获取数据 -> 预处理 -> 预测（无需再传递target_column）"""
        '''
        这里是从数据库里拿到相应的报警需求和配置，需要链接数据库，本地就先不搞了'''
        configs = fetch_contrast_configs()  # 拿到所需要的报警配置
        configs_target = configs[configs['GN'] == query_params['goal_name']]
        if not configs_target.empty:
            # 取第一行（Series类型），再转为字典
            first_row_dict = configs_target.iloc[0].to_dict()
        else:
            self.logger.info(f"{replace_equip_id(self.target_column,self.equip)}不在报警范围内")
            return []
        #__________

        try:

            raw_data = data_select(goal_name=query_params['goal_name'],
                                   equip = self.equip,
                        time1=query_params['start_time'],
                        time2=query_params['end_time'],
                                   logger = self.logger,
                                   extra_para=self.shutdown_flag)
            raw_data = raw_data[~raw_data.index.duplicated(keep='first')]
            if self.target_column == 'W3.QY.ZJ_QY_1_{eqid}_GENRPM':
                raw_data = raw_data[raw_data[replace_equip_id(self.target_column,self.equip)]>500]
            raw_data = clean_wind_power_data(
                df=raw_data,
                wind_speed_col=replace_equip_id(self.shutdown_flag[1],self.equip),
                power_col=replace_equip_id(self.shutdown_flag[2],self.equip),
                contamination=0.05,
                n_neighbors=30
            )
            # if len(raw_data[raw_data[replace_equip_id(self.shutdown_flag[0],self.equip)].isin([2,3,4,5])]) > 0:
            #     self.logger.info(f"predictor--{replace_equip_id(self.target_column,self.equip)}存在停机或故障，不进行判断")
            #     return []
            raw_data = raw_data[raw_data[replace_equip_id(self.shutdown_flag[0], self.equip)].isin([1,6])]


            if raw_data.empty:
                self.logger.info(f"{self.target_column}API返回空数据")
                raise ValueError("API返回空数据")
            raw_data_new_name = []
            for equip_name in raw_data.columns:
                raw_data_new_name.append(self.replace_id2_equip(equip_name,self.equip))
            raw_data_for_pre = raw_data.copy()
            raw_data_for_pre.columns = raw_data_new_name



            correct_feature_order = self.model.feature_names_in_

            processed_data = self.preprocess_data(raw_data_for_pre)
            predict_data = processed_data[correct_feature_order]

            predictions = self.model.predict(predict_data)


            self.logger.info(f"{replace_equip_id(self.target_column,self.equip)}拟合过程结束")

        except Exception as e:
            self.logger.error(f"predictor.py {replace_equip_id(self.target_column,self.equip)}预测过程出错:{e}")
            return pd.DataFrame()

        try:
            residual_res = raw_data[replace_equip_id(self.target_column,self.equip)] - predictions

        except Exception as e:
            self.logger.error("残差文件出错",e)

        try:
            alerts_res_list = alerts.judge_residuals(residual_res,
                                   self.residuals_upper,
                                   self.residuals_lower)
            '''
            这里是输出本地报警文件的，现在使用的是将报警文件插入到数据库里
            # alerts_res = {self.target_column:{'model':'拟合模型',
            #                                       '报警':  alerts.judge_residuals(residual_res,
            #                                                         self.residuals_upper,
            #                                                         self.residuals_lower),
            #                                   '真实值':raw_data[[replace_equip_id(self.target_column,self.equip)]].to_json(orient='index'),
            #                                   '拟合值':predictions.tolist()}}
            # plotter = Plotter()
            # plotter.plot_predictions(raw_data[[self.target_column]],predictions,output_path=True,target_column=self.target_column)

            # 获取当前日期
            # current_date = datetime.datetime.now().strftime('%Y-%m-%d')
            # current_date = query_params['start_time'].replace(' ', '_').replace(':', '-')

            # 定义文件路径和文件名
            # file_name = 'alert_records.jsonl'

            # 拼接日期和文件名
            # alert_record_file_path = f'src/alerts/alerts_result/{current_date}_{file_name}'

            # alerts.ensure_jsonl_exists(alert_record_file_path,logger=self.logger)

            # alerts.append_to_jsonl(alert_record_file_path,alerts_res)


            # self.logger.info(f"{self.target_column}告警文件输出完毕")
            '''
            alerts_judge = sum(alerts_res_list) / len(alerts_res_list)



       #目前只有一个风场即双苗尖风电场
            self.logger.info(f"predictor--{replace_equip_id(self.target_column,self.equip)}异常值为{alerts_judge}")
            if alerts_judge>self.alarm_thresh:
                start_time = datetime.strptime(query_params['start_time'], '%Y-%m-%d %H:%M:%S')
                end_time = datetime.strptime(query_params['end_time'], '%Y-%m-%d %H:%M:%S')
                """"""
                alerts_res = [{'alarm_config_id':first_row_dict['id']
                    ,'alarm_level':1
                    ,'alarm_type':4
                    ,'station':first_row_dict['station']
                    ,'equipment_type': first_row_dict['equipment_type']
                    ,'equipment_num': self.equip
                    ,'GN': replace_equip_id(self.target_column,self.equip)
                    ,'ED': first_row_dict['ED']
                    ,'description': '拟合残差分析异常'
                    ,'create_time':datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    ,'component_type': first_row_dict['component_type']
                    ,'params_type': first_row_dict['params_type']
                    ,'start_time': start_time
                    ,'end_time': end_time
                    ,'duration': int((end_time - start_time).total_seconds())
                
                               }]
                # alerts_res = []

                alerts_res_2 = [residual_res,alerts_res_list,raw_data[replace_equip_id(self.target_column,self.equip)],predictions,alerts_judge,replace_equip_id(self.target_column,self.equip)]
                return alerts_res,alerts_res_2
            else:
                return []
        except Exception as e:
            self.logger.error("报警文件出错",e)
            return []

        # self.logger.info(f"{self.target_column}报警结果已记录为{file_name}")




