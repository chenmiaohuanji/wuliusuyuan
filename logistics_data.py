import uuid
import random
import time
from typing import List, Dict, Any
from pprint import pprint  # 用于更美观地打印数据


class LogisticsDataGenerator:
    """物流数据生成器，用于创建示例数据"""

    def __init__(self):
        # 示例数据选项
        self.product_types = ["electronics", "food", "clothing", "medicine", "furniture"]
        self.locations = ["warehouse_A", "warehouse_B", "port_X", "port_Y", "city_1", "city_2", "city_3"]
        self.status_options = ["in_transit", "delivered", "processing", "delayed", "customs_check"]
        self.transport_types = ["truck", "ship", "plane", "train"]

    def generate_random_logistics_data(self) -> Dict[str, Any]:
        """生成随机的物流信息数据"""
        product_type = random.choice(self.product_types)

        # 根据产品类型调整数据
        if product_type in ["food", "medicine"]:  # 简化条件判断
            has_temperature = True
        else:
            has_temperature = random.choice([True, False])

        # 先选择起点，再选择不同的终点
        origin = random.choice(self.locations)
        # 确保终点与起点不同
        possible_destinations = [loc for loc in self.locations if loc != origin]
        destination = random.choice(possible_destinations)

        data = {
            "shipment_id": f"SHIP-{uuid.uuid4().hex[:8].upper()}",
            "product_type": product_type,
            "weight": round(random.uniform(1.0, 1000.0), 2),
            "quantity": random.randint(1, 1000),
            "origin": origin,
            "destination": destination,
            "status": random.choice(self.status_options),
            "transport_type": random.choice(self.transport_types),
            "distance": round(random.uniform(10, 10000), 1),
            "timestamp": time.time() - random.randint(0, 86400 * 7)  # 过去一周内的时间
        }

        if has_temperature:
            data["temperature"] = round(random.uniform(-10, 30), 1)
            data["humidity"] = round(random.uniform(20, 90), 1)

        return data

    def generate_batch_data(self, count: int) -> List[Dict[str, Any]]:
        """生成一批物流数据"""
        return [self.generate_random_logistics_data() for _ in range(count)]


class LogisticsDataManager:
    """物流数据管理器，用于管理物流数据"""

    def __init__(self):
        self.generator = LogisticsDataGenerator()
        self.data_store = {}  # 存储所有物流数据，以shipment_id为键

    def create_new_shipment(self) -> Dict[str, Any]:
        """创建新的物流记录"""
        shipment_data = self.generator.generate_random_logistics_data()
        self.data_store[shipment_data["shipment_id"]] = shipment_data
        return shipment_data

    def get_shipment_data(self, shipment_id: str) -> Dict[str, Any]:
        """获取特定物流记录"""
        return self.data_store.get(shipment_id)

    def update_shipment_status(self, shipment_id: str, new_status: str, location: str) -> bool:
        """更新物流状态"""
        if shipment_id not in self.data_store:
            return False

        self.data_store[shipment_id]["status"] = new_status
        self.data_store[shipment_id]["current_location"] = location
        self.data_store[shipment_id]["last_updated"] = time.time()
        return True

    def get_all_shipments(self) -> List[Dict[str, Any]]:
        """获取所有物流记录"""
        return list(self.data_store.values())

    def get_shipments_by_status(self, status: str) -> List[Dict[str, Any]]:
        """按状态获取物流记录"""
        return [shipment for shipment in self.data_store.values() if shipment["status"] == status]


def main():
    """主函数，演示物流数据管理系统的使用"""
    print("=== 物流数据管理系统演示 ===")

    # 创建物流数据管理器
    manager = LogisticsDataManager()

    # 生成10个物流记录
    print("\n1. 生成10个物流记录...")
    for _ in range(10):
        manager.create_new_shipment()
    print(f"已生成 {len(manager.get_all_shipments())} 个物流记录")

    # 显示第一个物流记录的详细信息
    all_shipments = manager.get_all_shipments()
    if all_shipments:
        first_shipment_id = all_shipments[0]["shipment_id"]
        print(f"\n2. 第一个物流记录 ({first_shipment_id}) 的详细信息:")
        pprint(manager.get_shipment_data(first_shipment_id))

    # 展示不同状态的物流记录数量
    print("\n3. 各状态物流记录数量:")
    statuses = ["in_transit", "delivered", "processing", "delayed", "customs_check"]
    for status in statuses:
        count = len(manager.get_shipments_by_status(status))
        if count > 0:
            print(f"   {status}: {count} 条")

    # 更新一个物流记录的状态
    if all_shipments:
        print(f"\n4. 更新物流记录 {first_shipment_id} 的状态...")
        success = manager.update_shipment_status(
            first_shipment_id,
            "delivered",
            "city_3"
        )
        if success:
            print(f"更新后的状态: {manager.get_shipment_data(first_shipment_id)['status']}")
            print(f"当前位置: {manager.get_shipment_data(first_shipment_id)['current_location']}")

    print("\n=== 演示结束 ===")


if __name__ == "__main__":
    main()
