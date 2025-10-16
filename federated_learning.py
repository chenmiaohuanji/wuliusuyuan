import numpy as np
from typing import List, Dict, Callable, Any
import json

class FederatedLearningNode:
    """联邦学习节点，运行在边缘设备上"""
    
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.local_model = None
        self.data = None
        self.model_architecture = None
    
    def set_model_architecture(self, architecture: Callable):
        """设置模型架构"""
        self.model_architecture = architecture
        self.local_model = architecture()
    
    def load_local_data(self, data: Dict[str, Any]):
        """加载本地数据"""
        self.data = data
    
    def train_local_model(self, epochs: int = 1, **kwargs) -> Dict[str, Any]:
        """训练本地模型（简化版）"""
        if not self.local_model or not self.data:
            raise ValueError("Model architecture and data must be set before training")
        
        # 这里是简化的训练过程
        # 实际应用中应该有真实的模型训练逻辑
        print(f"Node {self.node_id} training local model for {epochs} epochs")
        
        # 模拟训练后的模型参数更新
        new_weights = []
        for weight in self.local_model["weights"]:
            # 简单模拟参数更新，实际中应该是基于数据训练的结果
            new_weights.append(weight + np.random.normal(0, 0.01, size=weight.shape))
        
        self.local_model["weights"] = new_weights
        
        # 返回模型参数和训练统计信息
        return {
            "node_id": self.node_id,
            "model_weights": new_weights,
            "train_size": len(self.data.get("X", [])),
            "metrics": {
                "loss": np.random.uniform(0.1, 0.5),
                "accuracy": np.random.uniform(0.7, 0.95)
            }
        }
    
    def update_local_model(self, global_weights: List[np.ndarray]):
        """使用全局模型参数更新本地模型"""
        if not self.local_model:
            raise ValueError("Model architecture must be set before updating")
        
        self.local_model["weights"] = global_weights


class FederatedLearningServer:
    """联邦学习服务器，协调各节点训练并聚合模型"""
    
    def __init__(self):
        self.global_model = None
        self.nodes = {}
        self.model_architecture = None
    
    def register_node(self, node: FederatedLearningNode):
        """注册边缘节点"""
        self.nodes[node.node_id] = node
        if self.model_architecture:
            node.set_model_architecture(self.model_architecture)
    
    def set_model_architecture(self, architecture: Callable):
        """设置全局模型架构并同步到所有节点"""
        self.model_architecture = architecture
        self.global_model = architecture()
        
        # 同步模型架构到所有节点
        for node in self.nodes.values():
            node.set_model_architecture(architecture)
    
    def aggregate_models(self, local_updates: List[Dict[str, Any]]) -> List[np.ndarray]:
        """聚合本地模型更新，生成全局模型（简化版）"""
        if not local_updates:
            return self.global_model["weights"]
        
        # 简单加权平均聚合，权重基于训练数据量
        total_train_size = sum(update["train_size"] for update in local_updates)
        new_weights = []
        
        # 对每一层权重进行聚合
        for layer_idx in range(len(self.global_model["weights"])):
            weighted_sum = np.zeros_like(self.global_model["weights"][layer_idx])
            
            for update in local_updates:
                weight = update["train_size"] / total_train_size
                weighted_sum += weight * update["model_weights"][layer_idx]
            
            new_weights.append(weighted_sum)
        
        return new_weights
    
    def perform_round(self, epochs: int = 1) -> Dict[str, Any]:
        """执行一轮联邦学习"""
        if not self.nodes:
            raise ValueError("No nodes registered")
        
        # 收集各节点的本地训练结果
        local_updates = []
        for node in self.nodes.values():
            update = node.train_local_model(epochs)
            local_updates.append(update)
        
        # 聚合模型
        global_weights = self.aggregate_models(local_updates)
        self.global_model["weights"] = global_weights
        
        # 将全局模型分发到各节点
        for node in self.nodes.values():
            node.update_local_model(global_weights)
        
        # 计算平均性能指标
        avg_loss = np.mean([update["metrics"]["loss"] for update in local_updates])
        avg_accuracy = np.mean([update["metrics"]["accuracy"] for update in local_updates])
        
        return {
            "round_completed": True,
            "avg_loss": avg_loss,
            "avg_accuracy": avg_accuracy,
            "nodes_updated": len(self.nodes)
        }
    
    def get_global_model(self) -> Dict[str, Any]:
        """获取当前全局模型"""
        return self.global_model


# 示例模型架构
def simple_logistics_model():
    """简单的物流预测模型架构（示例）"""
    return {
        "name": "logistics_prediction_model",
        "weights": [
            np.random.randn(10, 5),  # 示例权重矩阵
            np.random.randn(5, 1)
        ],
        "bias": [
            np.random.randn(5),
            np.random.randn(1)
        ]
    }
