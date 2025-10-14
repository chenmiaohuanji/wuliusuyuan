import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import random
import hashlib
import json
from time import time
from typing import List, Dict, Any, Tuple
# 显示中文，Windows系统
plt.rcParams['font.sans-serif'] = 'SimHei'
# 支持符号
plt.rcParams['axes.unicode_minus'] = False




class LogisticsDataGenerator:
    """物流数据生成器，用于手动创建模拟数据"""

    def __init__(self):
        self.locations = ["上海仓库", "北京仓库", "广州仓库", "深圳仓库", "成都仓库",
                          "武汉仓库", "西安仓库", "杭州仓库", "南京仓库", "重庆仓库"]
        self.products = ["电子产品", "服装", "食品", "化妆品", "医疗器械",
                         "日用品", "办公用品", "家具", "汽车配件", "图书"]
        self.statuses = ["待出库", "运输中", "已到达", "已签收", "异常"]
        self.transport_modes = ["卡车", "火车", "飞机", "轮船"]

    def generate_single_shipment(self, shipment_id: int) -> Dict[str, Any]:
        """生成单个物流信息"""
        start_time = datetime.now() - timedelta(days=random.randint(1, 30))
        status = random.choice(self.statuses)

        # 根据状态确定时间
        if status == "待出库":
            end_time = None
        elif status == "已签收":
            end_time = start_time + timedelta(days=random.randint(1, 7))
        else:  # 运输中或已到达
            end_time = start_time + timedelta(days=random.randint(1, 5))

        return {
            "shipment_id": shipment_id,
            "product_type": random.choice(self.products),
            "quantity": random.randint(1, 1000),
            "source": random.choice(self.locations),
            "destination": random.choice([loc for loc in self.locations if loc != self.locations[0]]),
            "transport_mode": random.choice(self.transport_modes),
            "start_time": start_time,
            "end_time": end_time,
            "status": status,
            "temperature": round(random.uniform(-10, 35), 1) if status == "运输中" else None,
            "humidity": round(random.uniform(20, 80), 1) if status == "运输中" else None,
            "edge_device_id": f"edge_{random.randint(1000, 9999)}"
        }

    def generate_data(self, num_shipments: int) -> pd.DataFrame:
        """生成多个物流信息并转换为DataFrame"""
        shipments = [self.generate_single_shipment(i) for i in range(num_shipments)]
        df = pd.DataFrame(shipments)
        return df


class EdgeDevice:
    """边缘设备模拟器，处理本地数据"""

    def __init__(self, device_id: str):
        self.device_id = device_id
        self.processed_data = []

    def process_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """处理物流数据，模拟边缘计算"""
        # 简单处理：添加时间戳和设备ID
        processed = data.copy()
        processed["processed_time"] = datetime.now()
        processed["processing_device"] = self.device_id

        # 模拟边缘计算的简单分析
        if processed["status"] == "运输中" and processed["temperature"] is not None:
            if processed["temperature"] > 30 or processed["temperature"] < 0:
                processed["temperature_alert"] = True
            else:
                processed["temperature_alert"] = False

        self.processed_data.append(processed)
        return processed


class DataEncryptor:
    """数据加密器，负责数据加密和解密"""

    def __init__(self, key: str = "default_key"):
        self.key = key.encode()

    def encrypt(self, data: Dict[str, Any]) -> str:
        """加密数据"""
        # 简化的加密实现，实际应用中应使用更安全的加密算法
        data_str = json.dumps(data, default=str).encode()
        # 使用哈希函数模拟加密，实际中应使用AES等加密算法
        encrypted = hashlib.sha256(self.key + data_str).hexdigest()
        return encrypted

    def verify(self, data: Dict[str, Any], encrypted: str) -> bool:
        """验证数据是否与加密值匹配"""
        data_str = json.dumps(data, default=str).encode()
        computed_hash = hashlib.sha256(self.key + data_str).hexdigest()
        return computed_hash == encrypted


class Block:
    """区块链中的区块"""

    def __init__(self, index: int, timestamp: float, data: Dict[str, Any], previous_hash: str = ""):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        """计算区块的哈希值"""
        block_string = f"{self.index}{self.timestamp}{json.dumps(self.data, default=str)}{self.previous_hash}".encode()
        return hashlib.sha256(block_string).hexdigest()


class Blockchain:
    """区块链模拟器"""

    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self) -> Block:
        """创建创世区块"""
        return Block(0, time(), {"message": "Genesis Block"}, "0")

    def get_latest_block(self) -> Block:
        """获取链中最新的区块"""
        return self.chain[-1]

    def add_block(self, new_block: Block) -> bool:
        """添加新的区块到链中"""
        new_block.previous_hash = self.get_latest_block().hash
        new_block.hash = new_block.calculate_hash()

        # 简单的验证
        if self.is_chain_valid() and self.get_latest_block().index + 1 == new_block.index:
            self.chain.append(new_block)
            return True
        return False

    def is_chain_valid(self) -> bool:
        """验证区块链的完整性"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            # 检查当前区块的哈希是否有效
            if current_block.hash != current_block.calculate_hash():
                return False

            # 检查当前区块是否指向正确的前一个区块
            if current_block.previous_hash != previous_block.hash:
                return False

        return True


class FederatedLearningNode:
    """联邦学习节点，用于在不共享原始数据的情况下训练模型"""

    def __init__(self, node_id: str):
        self.node_id = node_id
        self.local_model = self.initialize_model()

    def initialize_model(self) -> Dict[str, Any]:
        """初始化本地模型"""

        return {
            "weights": np.random.rand(10).tolist(),
            "bias": random.random()
        }

    def train(self, local_data: pd.DataFrame) -> Dict[str, Any]:
        """使用本地数据训练模型，返回模型更新"""
        # 简化的训练过程，实际中会是更复杂的训练算法
        # 这里只是模拟训练，添加一些随机扰动作为更新
        updates = {
            "weights": [w + random.uniform(-0.1, 0.1) for w in self.local_model["weights"]],
            "bias": self.local_model["bias"] + random.uniform(-0.1, 0.1)
        }

        # 更新本地模型
        self.local_model = updates
        return updates


class FederatedLearningServer:
    """联邦学习服务器，聚合各个节点的模型更新"""

    def __init__(self):
        self.global_model = self.initialize_global_model()

    def initialize_global_model(self) -> Dict[str, Any]:
        """初始化全局模型"""
        return {
            "weights": np.random.rand(10).tolist(),
            "bias": random.random()
        }

    def aggregate(self, updates: List[Dict[str, Any]]) -> Dict[str, Any]:
        """聚合多个节点的模型更新"""
        if not updates:
            return self.global_model

        # 简单的平均聚合
        num_updates = len(updates)

        # 聚合权重
        aggregated_weights = []
        for i in range(len(self.global_model["weights"])):
            avg_weight = sum(update["weights"][i] for update in updates) / num_updates
            aggregated_weights.append(avg_weight)

        # 聚合偏置
        aggregated_bias = sum(update["bias"] for update in updates) / num_updates

        # 更新全局模型
        self.global_model = {
            "weights": aggregated_weights,
            "bias": aggregated_bias
        }

        return self.global_model


class LogisticsTrackingSystem:
    """物流信息追溯系统，整合各个模块"""

    def __init__(self):
        self.data_generator = LogisticsDataGenerator()
        self.edge_devices = {}
        self.encryptor = DataEncryptor()
        self.blockchain = Blockchain()
        self.fl_nodes = {}
        self.fl_server = FederatedLearningServer()
        self.all_data = None

    def generate_logistics_data(self, num_shipments: int) -> pd.DataFrame:
        """生成物流数据"""
        self.all_data = self.data_generator.generate_data(num_shipments)
        return self.all_data

    def add_edge_device(self, device_id: str) -> EdgeDevice:
        """添加边缘设备"""
        device = EdgeDevice(device_id)
        self.edge_devices[device_id] = device
        return device

    def process_data_at_edge(self, data: Dict[str, Any], device_id: str) -> Dict[str, Any]:
        """在边缘设备上处理数据"""
        if device_id not in self.edge_devices:
            self.add_edge_device(device_id)
        return self.edge_devices[device_id].process_data(data)

    def encrypt_logistics_data(self, data: Dict[str, Any]) -> Tuple[Dict[str, Any], str]:
        """加密物流数据"""
        encrypted = self.encryptor.encrypt(data)
        return data, encrypted

    def add_to_blockchain(self, data: Dict[str, Any]) -> bool:
        """将数据添加到区块链"""
        # 先加密数据
        _, encrypted_data = self.encrypt_logistics_data(data)

        # 创建新区块
        new_block = Block(
            index=len(self.blockchain.chain),
            timestamp=time(),
            data={
                "original_data_hash": encrypted_data,
                "shipment_id": data.get("shipment_id"),
                "status": data.get("status")
            }
        )

        # 添加到区块链
        return self.blockchain.add_block(new_block)

    def verify_data_integrity(self, data: Dict[str, Any]) -> bool:
        """验证数据完整性"""
        # 查找区块链中对应的区块
        target_id = data.get("shipment_id")
        for block in self.blockchain.chain[1:]:  # 跳过创世区块
            if block.data.get("shipment_id") == target_id:
                # 验证数据是否与区块链中的哈希匹配
                encrypted = self.encryptor.encrypt(data)
                return block.data.get("original_data_hash") == encrypted
        return False

    def add_fl_node(self, node_id: str) -> FederatedLearningNode:
        """添加联邦学习节点"""
        node = FederatedLearningNode(node_id)
        self.fl_nodes[node_id] = node
        return node

    def run_federated_learning(self, node_data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """运行联邦学习流程"""
        # 确保所有节点都已注册
        for node_id in node_data.keys():
            if node_id not in self.fl_nodes:
                self.add_fl_node(node_id)

        # 各节点训练本地模型
        updates = []
        for node_id, data in node_data.items():
            update = self.fl_nodes[node_id].train(data)
            updates.append(update)

        # 服务器聚合更新
        global_model = self.fl_server.aggregate(updates)
        return global_model

    def visualize_logistics_status(self):
        """可视化物流状态分布"""
        if self.all_data is None:
            print("没有可可视化的数据，请先生成物流数据")
            return

        plt.figure(figsize=(12, 6))
        status_counts = self.all_data["status"].value_counts()
        sns.barplot(x=status_counts.index, y=status_counts.values)
        plt.title("物流状态分布")
        plt.xlabel("状态")
        plt.ylabel("数量")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    def visualize_transport_modes(self):
        """可视化运输方式分布"""
        if self.all_data is None:
            print("没有可可视化的数据，请先生成物流数据")
            return

        plt.figure(figsize=(12, 6))
        transport_counts = self.all_data["transport_mode"].value_counts()
        plt.pie(transport_counts.values, labels=transport_counts.index, autopct='%1.1f%%')
        plt.title("运输方式分布")
        plt.tight_layout()
        plt.show()

    def visualize_product_distribution(self):
        """可视化产品类型分布"""
        if self.all_data is None:
            print("没有可可视化的数据，请先生成物流数据")
            return

        plt.figure(figsize=(14, 8))
        product_counts = self.all_data.groupby(["product_type", "status"]).size().unstack()
        product_counts.plot(kind="bar", stacked=True)
        plt.title("不同产品类型的物流状态分布")
        plt.xlabel("产品类型")
        plt.ylabel("数量")
        plt.xticks(rotation=45)
        plt.legend(title="状态")
        plt.tight_layout()
        plt.show()


# 主函数，演示系统功能
def main():
    # 创建物流追溯系统
    system = LogisticsTrackingSystem()

    # 生成100条物流数据
    print("生成物流数据...")
    logistics_data = system.generate_logistics_data(100)
    print(f"生成了 {len(logistics_data)} 条物流数据")
    print(logistics_data.head())

    # 可视化数据
    print("\n展示物流状态分布...")
    system.visualize_logistics_status()

    print("\n展示运输方式分布...")
    system.visualize_transport_modes()

    print("\n展示产品类型分布...")
    system.visualize_product_distribution()

    # 模拟边缘计算处理
    print("\n模拟边缘计算处理数据...")
    processed_data_list = []
    for _, row in logistics_data.iterrows():
        data_dict = row.to_dict()
        # 使用数据中的边缘设备ID
        processed_data = system.process_data_at_edge(data_dict, data_dict["edge_device_id"])
        processed_data_list.append(processed_data)

    print(f"已处理 {len(processed_data_list)} 条数据")
    print("处理后的第一条数据:")
    print(processed_data_list[0])

    # 模拟区块链存储和验证
    print("\n将数据添加到区块链...")
    for i, data in enumerate(processed_data_list[:10]):  # 只添加前10条数据到区块链
        success = system.add_to_blockchain(data)
        if success:
            print(f"第 {i + 1} 条数据已成功添加到区块链")

    print(f"区块链当前长度: {len(system.blockchain.chain)}")
    print(f"区块链是否有效: {system.blockchain.is_chain_valid()}")

    # 验证数据完整性
    test_data = processed_data_list[0]
    is_valid = system.verify_data_integrity(test_data)
    print(f"第一条数据的完整性验证结果: {'有效' if is_valid else '无效'}")

    # 篡改数据并重新验证
    tampered_data = test_data.copy()
    tampered_data["quantity"] = 9999  # 篡改数据
    is_valid_tampered = system.verify_data_integrity(tampered_data)
    print(f"篡改后的数据完整性验证结果: {'有效' if is_valid_tampered else '无效'}")

    # 模拟联邦学习
    print("\n运行联邦学习流程...")
    # 将数据分配给3个节点
    node_data = {
        "node_1": logistics_data[:30],
        "node_2": logistics_data[30:60],
        "node_3": logistics_data[60:]
    }

    # 运行联邦学习
    global_model = system.run_federated_learning(node_data)
    print("联邦学习完成，全局模型参数:")
    print(f"权重: {[round(w, 4) for w in global_model['weights']]}")
    print(f"偏置: {round(global_model['bias'], 4)}")


if __name__ == "__main__":
    main()
