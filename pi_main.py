#!/usr/bin/env python3
import time
import json
import requests
import logging
import hashlib
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    handlers=[
                        logging.FileHandler("pi_logistics.log"),
                        logging.StreamHandler()
                    ])
logger = logging.getLogger('pi_main')

# API配置
API_BASE_URL = "http://localhost:5001/api"
# 如果后端运行在另一台设备上，修改为对应IP
# API_BASE_URL = "http://192.168.x.x:5001/api"

# 尝试导入模块
try:
    from raspberry_sensor_interface import RaspberryPiSensorInterface
    from data_encryption import DataEncryption
    print("成功导入自定义模块")
except ImportError as e:
    print(f"导入模块失败: {str(e)}")
    # 为Windows环境提供简化实现
    class SimpleEncryption:
        def hash_data(self, data):
            return hashlib.sha256(str(data).encode()).hexdigest()
        
        def encrypt_data(self, data):
            return str(data).encode()
        
        def decrypt_data(self, encrypted_data):
            return encrypted_data.decode()
    
    DataEncryption = SimpleEncryption
    
    class SimpleSensorInterface:
        def __init__(self, device_id, location, encryption_module):
            self.device_id = device_id
            self.location = location
            self.encryption = encryption_module
        
        def read_sensors(self):
            return {
                "timestamp": time.time(),
                "device_id": self.device_id,
                "location": self.location,
                "temperature": 25.5,
                "humidity": 60.0
            }
        
        def collect_logistics_data(self, shipment_info=None):
            import uuid
            # 生成传感器数据
            sensor_data = {
                "时间戳": time.time(),
                "设备ID": self.device_id,
                "位置": self.location,
                "温度": 25.5,
                "湿度": 60.0
            }
            
            # 创建物流数据
            logistics_data = sensor_data.copy()
            # 确保包含必要字段
            if "shipment_id" not in logistics_data:
                logistics_data["shipment_id"] = f"SHIP-{uuid.uuid4().hex[:6]}"
            if "product_type" not in logistics_data:
                logistics_data["product_type"] = "默认产品"
            if "status" not in logistics_data:
                logistics_data["status"] = "in_transit"
            
            # 合并提供的物流信息
            if shipment_info:
                logistics_data.update(shipment_info)
            
            # 生成唯一ID
            data_id = str(uuid.uuid4())
            
            return {
                "metadata": {
                    "id": data_id,
                    "device_id": self.device_id,
                    "location": self.location,
                    "timestamp": time.time(),
                    "data_hash": self.encryption.hash_data(str(logistics_data))
                },
                "encrypted_content": str(logistics_data)
            }
    
    RaspberryPiSensorInterface = SimpleSensorInterface
    print("使用Windows兼容的简化接口")


class RaspberryPiLogisticsSystem:
    """树莓派物流追踪系统主类"""
    
    def __init__(self, device_id, location):
        # 初始化加密模块
        self.encryption = DataEncryption()
        # 初始化传感器接口
        self.sensor_interface = RaspberryPiSensorInterface(
            device_id=device_id,
            location=location,
            encryption_module=self.encryption
        )
        # 设备信息
        self.device_id = device_id
        self.location = location
        logger.info(f"初始化设备 {device_id}，位置: {location}")
    
    def collect_and_upload_data(self, shipment_info=None):
        """收集传感器数据并上传到服务器"""
        try:
            # 生成物流信息（如果未提供）
            if not shipment_info:
                shipment_info = {
                    "shipment_id": f"SHIP-{hash(self.device_id + str(time.time())) % 1000000:06X}",
                    "product_type": "电子产品",
                    "weight": 10.5,
                    "quantity": 1,
                    "current_location": self.location,
                    "status": "in_transit"
                }
            
            # 收集物流数据
            logger.info("开始收集物流数据")
            encrypted_data = self.sensor_interface.collect_logistics_data(shipment_info)
            
            # 打印收集到的数据（用于调试）
            print(f"收集到的物流数据: {json.dumps(encrypted_data['metadata'], ensure_ascii=False)}")
            
            # 上传数据到服务器
            url = f"{API_BASE_URL}/data/sensors"
            print(f"正在上传数据到: {url}")
            response = requests.post(
                url,
                json=encrypted_data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"数据上传成功: {result}")
                print(f"数据上传成功: {result}")
                return True
            else:
                logger.error(f"数据上传失败，状态码: {response.status_code}, 响应: {response.text}")
                print(f"数据上传失败: 状态码 {response.status_code}")
                print(f"响应: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"收集或上传数据时出错: {str(e)}")
            print(f"错误: {str(e)}")
            return False
    
    def run(self, interval=10):
        """运行主循环，定期收集和上传数据"""
        logger.info(f"开始运行主循环，数据收集间隔: {interval}秒")
        
        try:
            while True:
                # 直接使用传感器接口读取数据并打印（用于调试）
                sensor_data = self.sensor_interface.read_sensors()
                print(f"读取到的传感器数据: {sensor_data}")
                
                # 生成物流信息
                shipment_info = {
                    "shipment_id": f"SHIP-{hash(self.device_id + str(time.time())) % 1000000:06X}",
                    "product_type": "电子产品",
                    "current_location": self.location
                }
                
                # 收集和上传数据
                self.collect_and_upload_data(shipment_info)
                
                # 等待指定时间
                time.sleep(interval)
                
        except KeyboardInterrupt:
            logger.info("接收到终止信号，正在关闭系统...")
        except Exception as e:
            logger.error(f"主循环出错: {str(e)}")
            print(f"主循环错误: {str(e)}")
        finally:
            # 清理GPIO资源（仅在Linux/Raspberry Pi环境）
            try:
                import platform
                if platform.system() != 'Windows':
                    import RPi.GPIO as GPIO
                    GPIO.cleanup()
            except:
                pass
            logger.info("系统已关闭")

if __name__ == "__main__":
    # 从环境变量或默认值获取配置
    device_id = os.getenv("DEVICE_ID", "rpi_4b_001")
    location = os.getenv("LOCATION", "truck_101")
    
    # 创建并运行系统
    system = RaspberryPiLogisticsSystem(
        device_id=device_id,
        location=location
    )
    
    # 先进行一次传感器读取测试
    print("测试传感器读取...")
    test_data = system.sensor_interface.read_sensors()
    print(f"测试数据: {test_data}")
    
    # 运行主循环，每10秒收集一次数据
    system.run(interval=10)

