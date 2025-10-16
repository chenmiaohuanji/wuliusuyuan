import time
import uuid
from typing import Dict, Any, List
import numpy as np

class EdgeDevice:
    """边缘设备类，模拟物流节点上的边缘硬件"""
    
    def __init__(self, device_id: str, location: str, encryption_module):
        self.device_id = device_id
        self.location = location
        self.encryption = encryption_module
        self.federated_node = None
        self.last_data = None
        self.status = "active"
        
    def set_federated_node(self, federated_node):
        """关联联邦学习节点"""
        self.federated_node = federated_node
    
    def collect_logistics_data(self, logistics_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        收集物流数据并进行初步处理
        
        参数:
            logistics_info: 原始物流信息
            
        返回:
            处理后的加密数据
        """
        # 生成唯一标识符
        data_id = str(uuid.uuid4())
        
        # 添加元数据
        processed_data = {
            "id": data_id,
            "device_id": self.device_id,
            "location": self.location,
            "timestamp": time.time(),
            "logistics_info": logistics_info,
            "data_hash": self.encryption.hash_data(str(logistics_info))
        }
        
        self.last_data = processed_data
        
        # 加密敏感信息
        encrypted_data = {
            "metadata": {
                "id": data_id,
                "device_id": self.device_id,
                "location": self.location,
                "timestamp": processed_data["timestamp"],
                "data_hash": processed_data["data_hash"]
            },
            "encrypted_content": self.encryption.encrypt_data(str(logistics_info))
        }
        
        return encrypted_data
    
    def process_local_data(self, encrypted_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        在边缘设备上本地处理数据
        
        参数:
            encrypted_data: 加密的数据
            
        返回:
            处理结果
        """
        # 解密数据
        decrypted_content = self.encryption.decrypt_data(encrypted_data["encrypted_content"])
        logistics_info = eval(decrypted_content)  # 实际应用中应使用更安全的反序列化
        
        # 本地简单处理：提取特征用于联邦学习
        features = self._extract_features(logistics_info)
        
        return {
            "metadata": encrypted_data["metadata"],
            "local_features": features,
            "processing_timestamp": time.time()
        }
    
    def _extract_features(self, logistics_info: Dict[str, Any]) -> List[float]:
        """从物流信息中提取特征（示例方法）"""
        # 这里只是示例，实际应用中应根据具体需求设计特征提取方法
        features = []
        
        # 提取数值特征
        if "weight" in logistics_info:
            features.append(logistics_info["weight"])
        if "distance" in logistics_info:
            features.append(logistics_info["distance"])
        if "temperature" in logistics_info:
            features.append(logistics_info["temperature"])
        if "humidity" in logistics_info:
            features.append(logistics_info["humidity"])
            
        # 补充缺失特征，确保特征长度一致
        while len(features) < 5:
            features.append(0.0)
            
        return features
    
    def get_status(self) -> Dict[str, Any]:
        """获取设备状态"""
        return {
            "device_id": self.device_id,
            "location": self.location,
            "status": self.status,
            "last_data_time": self.last_data["timestamp"] if self.last_data else None,
            "federated_learning_enabled": self.federated_node is not None
        }
