import random
import requests
import json
from datetime import datetime
import uuid
import os
import sys
import time

# 导入GPIO模拟模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from gpio_mock import (
    simulate_dht22_read as read_dht22_sensor,
    simulate_bh1750_read as read_bh1750_sensor,
    simulate_vibration_read as read_vibration_sensor,
    simulate_rain_sensor_read as read_rain_sensor,
    simulate_light_sensor_read as read_light_sensor
)


# 添加缺失的get_device_status函数实现
def get_device_status():
    """获取设备状态的模拟实现"""
    # 模拟设备状态（在线/离线）
    status = "online" if random.random() < 0.95 else "offline"  # 95%概率在线
    # 模拟电池电量
    battery_level = round(random.uniform(20.0, 100.0), 1) if status == "online" else 0.0

    return {
        'status': status,
        'battery_level': battery_level,
        'signal_strength': round(random.uniform(50.0, 100.0), 1) if status == "online" else 0.0
    }


# 配置
API_BASE_URL = "http://localhost:5001/api"
SIMULATION_INTERVAL = 3  # 每3秒生成一次数据
NUM_DEVICES = 3  # 模拟3个设备


class SimulatedSensorStream:
    """模拟传感器数据流生成器"""

    def __init__(self):
        # 设备配置
        self.devices = [
            {"id": f"device_{i}", "location": self._get_random_location()}
            for i in range(NUM_DEVICES)
        ]

        # 物流状态列表
        self.statuses = ["in_transit", "delivered", "processing", "delayed", "customs_check"]

        # 产品类型列表
        self.product_types = ["电子产品", "食品", "服装", "医疗器械", "日用品"]

        # 运输方式列表
        self.transport_types = ["truck", "train", "airplane", "ship"]

        print(f"初始化模拟传感器数据流服务，设备数量: {NUM_DEVICES}")

    def _get_random_location(self):
        """生成随机位置"""
        locations = ["上海仓库", "北京仓库", "广州仓库", "深圳仓库", "成都仓库",
                     "武汉仓库", "西安仓库", "杭州仓库", "南京仓库", "重庆仓库"]
        return random.choice(locations)

    def _generate_shipment_data(self, device_id, location):
        """生成物流相关数据"""
        # 生成随机物流ID
        shipment_id = f"SHIP-{uuid.uuid4().hex[:8].upper()}"

        # 随机选择出发地和目的地（确保不同）
        locations = ["上海仓库", "北京仓库", "广州仓库", "深圳仓库", "成都仓库"]
        origin = random.choice(locations)
        destination = random.choice([loc for loc in locations if loc != origin])

        # 读取模拟传感器数据 - 修正调用方式和返回值处理
        sensor_data = read_dht22_sensor(1)  # 使用任意引脚号
        temperature = sensor_data['温度']
        humidity = sensor_data['湿度']
        light_intensity = read_bh1750_sensor()
        vibration = read_vibration_sensor(2)  # 使用任意引脚号
        rain_value = read_rain_sensor(3)  # 使用任意引脚号
        light_sensor_value = read_light_sensor(4)  # 使用任意引脚号
        device_status = get_device_status()

        # 创建完整的传感器数据
        return {
            "metadata": {
                "shipment_id": shipment_id,
                "device_id": device_id,
                "location": location,
                "timestamp": time.time()
            },
            "sensor_data": {
                "温度": temperature,
                "湿度": humidity,
                "光照强度": light_intensity,
                "震动": vibration,
                "雨滴原始值": rain_value,
                "光敏原始值": light_sensor_value,
                "设备状态": device_status
            },
            "logistics_info": {
                "shipment_id": shipment_id,
                "product_type": random.choice(self.product_types),
                "weight": round(random.uniform(10, 1000), 2),
                "quantity": random.randint(10, 1000),
                "origin": origin,
                "destination": destination,
                "status": random.choice(self.statuses),
                "transport_type": random.choice(self.transport_types),
                "distance": round(random.uniform(100, 2000), 2),
                "timestamp": time.time()
            }
        }

    def _upload_data(self, data):
        """上传数据到后端API"""
        try:
            response = requests.post(f"{API_BASE_URL}/data/upload", json=data)
            if response.status_code == 200:
                print(
                    f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 数据上传成功: {data['metadata']['shipment_id']}")
            else:
                print(
                    f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 数据上传失败: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 数据上传异常: {str(e)}")

    def start_stream(self):
        """启动模拟数据流"""
        print(f"开始模拟数据流，每{SIMULATION_INTERVAL}秒生成一次数据...")
        try:
            while True:
                # 为每个设备生成并上传数据
                for device in self.devices:
                    data = self._generate_shipment_data(device["id"], device["location"])
                    self._upload_data(data)

                # 等待指定的时间间隔
                time.sleep(SIMULATION_INTERVAL)
        except KeyboardInterrupt:
            print("模拟数据流已停止")


if __name__ == "__main__":
    # 初始化并启动模拟数据流
    streamer = SimulatedSensorStream()
    streamer.start_stream()
