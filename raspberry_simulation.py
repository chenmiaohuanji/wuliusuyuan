import time
import random
import json
from typing import Dict, Any, List
from logistics_data import LogisticsDataGenerator
from data_encryption import DataEncryption
from federated_learning import FederatedLearningServer, FederatedLearningNode, simple_logistics_model

class RaspberryPiSimulator:
    """树莓派设备模拟器"""
    
    def __init__(self, device_id: str, location: str):
        self.device_id = device_id
        self.location = location
        self.encryption = DataEncryption()
        self.generator = LogisticsDataGenerator()
        
        # 模拟传感器数据范围
        self.temperature_range = (5.0, 35.0)
        self.humidity_range = (30.0, 70.0)
        self.light_range = (10.0, 1000.0)
        
        # 当前状态
        self.current_shipment = None
        self.simulation_running = False
    
    def generate_sensor_data(self) -> Dict[str, Any]:
        """生成模拟传感器数据"""
        return {
            "timestamp": time.time(),
            "device_id": self.device_id,
            "location": self.location,
            "temperature": round(random.uniform(*self.temperature_range), 2),
            "humidity": round(random.uniform(*self.humidity_range), 2),
            "light_level": round(random.uniform(*self.light_range), 2),
            "vibration": random.choice([0, 1])  # 0: 无震动, 1: 有震动
        }
    
    def start_simulation(self, num_shipments: int = 5, interval: int = 10):
        """开始模拟"""
        self.simulation_running = True
        print(f"开始模拟树莓派设备 {self.device_id}...")
        
        for i in range(num_shipments):
            if not self.simulation_running:
                break
            
            # 生成新的物流信息
            self.current_shipment = self.generator.generate_random_logistics_data()
            print(f"\n模拟第 {i+1} 个物流包裹: {self.current_shipment['shipment_id']}")
            
            # 模拟物流过程中的不同阶段
            stages = ["processing", "in_transit", "delivered"]
            for stage in stages:
                if not self.simulation_running:
                    break
                
                # 更新物流状态
                self.current_shipment["status"] = stage
                self.current_shipment["current_location"] = f"{self.location}_{stage}"
                
                # 生成当前阶段的传感器数据
                sensor_data = self.generate_sensor_data()
                
                # 合并物流信息和传感器数据
                combined_data = {
                    **self.current_shipment,
                    **sensor_data
                }
                
                # 打印模拟数据
                print(f"  阶段: {stage}")
                print(f"  温度: {combined_data['temperature']}°C")
                print(f"  湿度: {combined_data['humidity']}%")
                print(f"  光照: {combined_data['light_level']} lux")
                
                # 模拟数据处理延迟
                time.sleep(interval)
        
        print("模拟结束")
    
    def stop_simulation(self):
        """停止模拟"""
        self.simulation_running = False
        print("正在停止模拟...")

class FederatedLearningSimulation:
    """联邦学习模拟"""
    
    def __init__(self, num_devices: int = 3):
        self.num_devices = num_devices
        self.simulators = []
        self.fl_server = FederatedLearningServer()
        self.fl_server.set_model_architecture(simple_logistics_model)
        
        # 创建模拟设备
        for i in range(num_devices):
            device_id = f"sim_rpi_{i+1}"
            location = f"truck_{i+1}"
            simulator = RaspberryPiSimulator(device_id, location)
            self.simulators.append(simulator)
            
            # 创建并注册联邦学习节点
            node = FederatedLearningNode(device_id)
            self.fl_server.register_node(node)
    
    def run_fl_simulation(self, num_rounds: int = 5, data_points_per_round: int = 10):
        """运行联邦学习模拟"""
        print(f"开始联邦学习模拟，{self.num_devices} 个设备参与...")
        
        for round_num in range(1, num_rounds + 1):
            print(f"\n===== 联邦学习第 {round_num} 轮 =====")
            
            # 为每个设备生成训练数据
            all_local_data = {}
            for simulator in self.simulators:
                device_id = simulator.device_id
                local_data = []
                
                # 生成多个数据点
                for _ in range(data_points_per_round):
                    # 生成物流数据
                    shipment = simulator.generator.generate_random_logistics_data()
                    # 生成传感器数据
                    sensor_data = simulator.generate_sensor_data()
                    # 提取特征（模拟）
                    features = self._extract_features(shipment, sensor_data)
                    # 生成标签（模拟）
                    label = self._generate_label(features)
                    
                    local_data.append((features, label))
                
                # 转换为模型训练格式
                X = np.array([item[0] for item in local_data])
                y = np.array([item[1] for item in local_data])
                all_local_data[device_id] = {"X": X, "y": y}
            
            # 执行联邦学习
            print("执行联邦学习...")
            
            # 模拟各节点训练
            local_updates = []
            for device_id, data in all_local_data.items():
                node = self.fl_server.nodes[device_id]
                node.load_local_data(data)
                update = node.train_local_model(epochs=3)
                local_updates.append(update)
            
            # 服务器聚合模型
            global_weights = self.fl_server.aggregate_models(local_updates)
            self.fl_server.global_model["weights"] = global_weights
            
            # 分发全局模型到各节点
            for node in self.fl_server.nodes.values():
                node.update_local_model(global_weights)
            
            # 计算平均性能指标
            avg_loss = np.mean([update["metrics"]["loss"] for update in local_updates])
            avg_accuracy = np.mean([update["metrics"]["accuracy"] for update in local_updates])
            
            print(f"聚合完成，平均损失: {avg_loss:.4f}, 平均准确率: {avg_accuracy:.4f}")
            
        print("\n联邦学习模拟完成")
    
    def _extract_features(self, shipment: Dict[str, Any], sensor_data: Dict[str, Any]) -> List[float]:
        """提取特征"""
        features = []
        
        # 从物流信息提取特征
        if "weight" in shipment:
            features.append(shipment["weight"])
        if "distance" in shipment:
            features.append(shipment["distance"])
        
        # 从传感器数据提取特征
        if "temperature" in sensor_data:
            features.append(sensor_data["temperature"])
        if "humidity" in sensor_data:
            features.append(sensor_data["humidity"])
        if "light_level" in sensor_data:
            features.append(sensor_data["light_level"])
            
        # 补充缺失特征，确保特征长度一致
        while len(features) < 5:
            features.append(0.0)
        
        return features
    
    def _generate_label(self, features: List[float]) -> float:
        """生成标签（模拟）"""
        # 简单的线性组合加上随机噪声
        return sum(features) * 0.15 + random.uniform(-0.5, 0.5)

# 运行完整模拟
if __name__ == "__main__":
    import numpy as np
    
    # 选项1: 模拟单个树莓派设备
    print("\n=== 选项1: 模拟单个树莓派设备 ===")
    simulator = RaspberryPiSimulator("rpi_sim_1", "truck_sim_1")
    try:
        simulator.start_simulation(num_shipments=3, interval=2)  # 简化模拟，间隔2秒
    except KeyboardInterrupt:
        simulator.stop_simulation()
    
    # 选项2: 运行联邦学习模拟
    print("\n=== 选项2: 运行联邦学习模拟 ===")
    fl_simulation = FederatedLearningSimulation(num_devices=3)
    fl_simulation.run_fl_simulation(num_rounds=3, data_points_per_round=5)
