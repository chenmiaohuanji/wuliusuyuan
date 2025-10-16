import time
import requests
import json
import numpy as np
from raspberry_sensor_interface import RaspberryPiSensorInterface
from data_encryption import DataEncryption
from federated_learning import FederatedLearningNode

class FLModelDeployer:
    """联邦学习模型部署器，负责在树莓派上训练和部署模型"""
    
    def __init__(self, device_id: str, location: str, server_url: str = "http://localhost:5001/api"):
        self.device_id = device_id
        self.location = location
        self.server_url = server_url
        
        # 初始化组件
        self.encryption = DataEncryption()
        self.sensor_interface = RaspberryPiSensorInterface(device_id, location, self.encryption)
        self.fl_node = FederatedLearningNode(device_id)
        
        # 本地数据缓存
        self.local_data_cache = []
        
        # 模型训练参数
        self.epochs = 3
        self.min_batch_size = 10
    
    def register_with_server(self):
        """向服务器注册边缘节点"""
        try:
            response = requests.post(f"{self.server_url}/federated/register", 
                                  json={"device_id": self.device_id, "location": self.location})
            if response.status_code == 200:
                print(f"节点 {self.device_id} 注册成功")
                # 获取初始模型
                self._get_global_model()
                return True
            else:
                print(f"节点注册失败: {response.text}")
                return False
        except Exception as e:
            print(f"注册过程发生错误: {str(e)}")
            return False
    
    def _get_global_model(self):
        """从服务器获取最新的全局模型"""
        try:
            response = requests.get(f"{self.server_url}/federated/model")
            if response.status_code == 200:
                global_model = response.json()
                # 更新本地模型
                self.fl_node.update_local_model(global_model["weights"])
                print(f"成功获取并更新全局模型")
        except Exception as e:
            print(f"获取全局模型失败: {str(e)}")
    
    def collect_and_process_data(self):
        """收集传感器数据并处理"""
        try:
            # 收集物流数据
            logistics_data = self.sensor_interface.collect_logistics_data()
            
            # 本地处理数据
            processed_data = self.sensor_interface.process_local_data(logistics_data)
            
            # 提取特征用于模型训练
            features = processed_data["local_features"]
            
            # 假设我们要预测运输时间（这里只是示例，实际中应该有真实的标签数据）
            # 在真实场景中，标签可能是历史数据或从其他系统获取
            label = self._generate_sample_label(features)
            
            # 将数据添加到本地缓存
            self.local_data_cache.append((features, label))
            
            # 发送加密数据到服务器
            self._send_data_to_server(logistics_data)
            
            # 如果数据量足够，执行本地训练并参与联邦学习
            if len(self.local_data_cache) >= self.min_batch_size:
                self._perform_local_training()
                # 清空缓存（或使用滑动窗口）
                self.local_data_cache = []
        except Exception as e:
            print(f"数据处理过程发生错误: {str(e)}")
    
    def _generate_sample_label(self, features: List[float]) -> float:
        """生成样本标签（示例方法，实际应用中应使用真实标签）"""
        # 这只是一个示例，实际应用中应该有真实的标签数据
        # 例如，根据历史数据预测运输时间或状态变化概率
        return sum(features) * 0.1 + np.random.normal(0, 0.5)
    
    def _send_data_to_server(self, data: Dict[str, Any]):
        """将加密数据发送到服务器"""
        try:
            response = requests.post(f"{self.server_url}/api/data/upload", json=data)
            if response.status_code != 200:
                print(f"数据上传失败: {response.text}")
        except Exception as e:
            print(f"数据上传过程发生错误: {str(e)}")
    
    def _perform_local_training(self):
        """执行本地模型训练"""
        try:
            # 准备训练数据
            X = np.array([item[0] for item in self.local_data_cache])
            y = np.array([item[1] for item in self.local_data_cache])
            
            # 加载数据到联邦学习节点
            self.fl_node.load_local_data({"X": X, "y": y})
            
            # 执行本地训练
            update = self.fl_node.train_local_model(epochs=self.epochs)
            
            # 发送模型更新到服务器
            self._send_model_update(update)
        except Exception as e:
            print(f"本地训练过程发生错误: {str(e)}")
    
    def _send_model_update(self, update: Dict[str, Any]):
        """发送模型更新到服务器"""
        try:
            response = requests.post(f"{self.server_url}/api/federated/update", json=update)
            if response.status_code == 200:
                print(f"模型更新成功发送")
                # 获取更新后的全局模型
                self._get_global_model()
            else:
                print(f"模型更新发送失败: {response.text}")
        except Exception as e:
            print(f"模型更新过程发生错误: {str(e)}")
    
    def run_decision_algorithm(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """运行决策算法，基于当前模型和输入数据生成决策"""
        try:
            # 提取特征
            features = self.sensor_interface._extract_features(input_data)
            
            # 使用本地模型进行预测
            # 这只是一个示例实现，实际中应该根据模型架构进行相应的预测
            prediction = self._model_predict(features)
            
            # 生成决策建议
            decision = self._generate_decision(prediction, input_data)
            
            return {
                "prediction": prediction,
                "decision": decision,
                "timestamp": time.time()
            }
        except Exception as e:
            print(f"决策算法执行错误: {str(e)}")
            return {"error": str(e)}
    
    def _model_predict(self, features: List[float]) -> float:
        """使用本地模型进行预测"""
        # 简化的预测实现，实际中应该根据模型架构进行相应的预测
        if not self.fl_node.local_model:
            return 0.0
        
        # 这里假设模型是简单的线性模型
        weights = self.fl_node.local_model["weights"][0]  # 获取第一层权重
        if len(weights) >= len(features):
            # 确保特征长度与权重匹配
            features_padded = features + [0.0] * (len(weights) - len(features))
            prediction = np.dot(weights[:len(features_padded)], features_padded)
            return float(prediction)
        return 0.0
    
    def _generate_decision(self, prediction: float, input_data: Dict[str, Any]) -> str:
        """基于预测结果生成决策建议"""
        # 示例决策逻辑，实际应用中应根据具体业务需求设计
        if "temperature" in input_data and input_data["temperature"] > 30:
            return "建议降低温度，当前温度过高"
        elif "humidity" in input_data and input_data["humidity"] > 80:
            return "建议降低湿度，当前湿度过高"
        elif prediction > 10.0:
            return "预测运输时间较长，建议优化路线"
        else:
            return "当前状态正常，继续监控"

# 运行部署脚本
if __name__ == "__main__":
    # 创建模型部署器实例
    deployer = FLModelDeployer("raspberry_1", "truck_123")
    
    # 向服务器注册
    if deployer.register_with_server():
        print("开始运行联邦学习模型部署器...")
        try:
            while True:
                # 收集和处理数据
                deployer.collect_and_process_data()
                
                # 如果有最新数据，运行决策算法
                if deployer.sensor_interface.last_data:
                    decision_result = deployer.run_decision_algorithm(deployer.sensor_interface.last_data)
                    print(f"决策结果: {decision_result}")
                
                # 每30秒执行一次
                time.sleep(30)
        except KeyboardInterrupt:
            print("停止模型部署器")
