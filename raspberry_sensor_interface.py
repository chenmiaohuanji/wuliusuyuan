import time
import base64
import uuid
from typing import Dict, Any, List

import numpy as np
import platform
import hashlib

# 根据平台选择GPIO模块
if platform.system() == 'Linux':
    try:
        """import RPi.GPIO as GPIO
        import board
        import adafruit_dht
        import smbus

        HAS_HARDWARE = True
    except ImportError:
        # 如果在Linux环境中无法导入硬件库，也使用模拟模块
        print("警告：无法导入树莓派硬件库，将使用模拟模式")
        import gpio_mock as GPIO

        HAS_HARDWARE = False"""
        import RPi.GPIO as GPIO
        print("RPi.GPIO导入成功")
        import board
        print("board导入成功")
        import adafruit_dht
        print("adafruit_dht导入成功")
        import smbus2 as smbus
        print("smbus导入成功")
        HAS_HARDWARE = True
    except ImportError as e:
        print(f"硬件库导入失败：{str(e)}")  # 打印具体错误的库
        import gpio_mock as GPIO
        HAS_HARDWARE = False
else:
    # 在Windows环境中使用模拟模块
    import gpio_mock as GPIO

    HAS_HARDWARE = False


class RaspberryPiSensorInterface:
    """树莓派传感器接口类，管理各种传感器数据采集"""

    def __init__(self, device_id: str, location: str, encryption_module):
        self.device_id = device_id
        self.location = location
        self.encryption = encryption_module
        self.last_data = None
        self.status = "active"
        self.has_hardware = HAS_HARDWARE

        # 传感器引脚定义
        self.dht_pin = 4  # GPIO4
        self.vibration_pin = 17  # GPIO17
        self.rain_pin = 25  # 雨滴传感器连接的GPIO引脚
        self.light_pin = 18  # 光敏电阻传感器引脚
        self.bh1750_address = 0x23
        GPIO.setup(self.vibration_pin, GPIO.IN)

        # 初始化传感器
        self._initialize_sensors()

    def _initialize_sensors(self):
        """初始化各种传感器"""
        try:
            if self.has_hardware:
                # 初始化温湿度传感器 (DHT22)
                self.dht_sensor = adafruit_dht.DHT22(board.D4)

                # 初始化光照传感器 (BH1750)
                self.bus = smbus.SMBus(1)

                # 初始化震动传感器
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(self.vibration_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
                
                # 初始化雨滴传感器
                from rain_sensor import RainSensor
                self.rain_sensor = RainSensor(pin=self.rain_pin, has_hardware=True)
                
                # 初始化光敏电阻传感器
                from light_sensor import LightSensor
                self.light_sensor = LightSensor(pin=self.light_pin, has_hardware=True)

                # 初始化GPS模块（示例，具体实现需根据硬件调整）
                self.gps_connected = False

                print(f"设备 {self.device_id} 传感器初始化成功")
            else:
                # 在模拟环境中设置GPIO
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(self.vibration_pin, GPIO.IN)
                print(f"设备 {self.device_id} 在模拟模式下初始化成功")
                # 在模拟环境中初始化光敏电阻传感器
                try:
                    from light_sensor import LightSensor
                    self.light_sensor = LightSensor(pin=self.light_pin, has_hardware=False)
                except Exception as e:
                    print(f"模拟环境下光敏电阻传感器初始化失败: {str(e)}")
        except Exception as e:
            print(f"传感器初始化失败: {str(e)}")
            self.status = "error"

    def _read_vibration_sensor(self):
        """读取801S震动传感器状态"""
        if not self.has_hardware:
            return GPIO.simulate_vibration_read(self.vibration_pin)

        # 801S输出低电平表示检测到震动（根据实际接线可能需要调整）
        value = GPIO.input(self.vibration_pin)
        # 转换为直观的状态表示：1=震动，0=静止
        return 1 if value == 0 else 0
    def read_sensors(self) -> Dict[str, Any]:
        """读取所有传感器数据"""
        try:
            sensor_data = {
                "时间戳": time.time(),
                "设备ID": self.device_id,
                "位置": self.location
            }

            # 读取温湿度数据
            try:
                if self.has_hardware:
                    # 添加重试机制
                    max_retries = 3
                    retry_count = 0
                    temperature = None
                    humidity = None
                    
                    while retry_count < max_retries and (temperature is None or humidity is None):
                        try:
                            temperature = self.dht_sensor.temperature
                            humidity = self.dht_sensor.humidity
                            retry_count += 1
                            # 如果读取失败，短暂延时后重试
                            if temperature is None or humidity is None:
                                time.sleep(0.5)
                        except Exception as inner_e:
                            print(f"温湿度传感器读取重试 {retry_count}/{max_retries}: {str(inner_e)}")
                            retry_count += 1
                            time.sleep(0.5)
                    
                    if temperature is not None and humidity is not None:
                        sensor_data["温度"] = round(temperature, 2)
                        sensor_data["湿度"] = round(humidity, 2)
                    else:
                        # 多次尝试后仍然失败，使用模拟数据作为备选
                        print("温湿度传感器多次读取失败，使用模拟数据作为备选")
                        if hasattr(GPIO, 'simulate_dht22_read'):
                            dht_data = GPIO.simulate_dht22_read(self.dht_pin)
                            sensor_data["温度"] = dht_data["temperature"]
                            sensor_data["湿度"] = dht_data["humidity"]
                else:
                    # 使用模拟数据
                    dht_data = GPIO.simulate_dht22_read(self.dht_pin)
                    sensor_data["温度"] = dht_data["temperature"]
                    sensor_data["湿度"] = dht_data["humidity"]
            except Exception as e:
                print(f"温湿度传感器读取错误: {str(e)}")
                # 如果读取失败，无论是否有硬件，都使用模拟数据作为备用
                if hasattr(GPIO, 'simulate_dht22_read'):
                    dht_data = GPIO.simulate_dht22_read(self.dht_pin)
                    sensor_data["温度"] = dht_data["temperature"]
                    sensor_data["湿度"] = dht_data["humidity"]

            # 读取光照强度
            try:
                if self.has_hardware:
                    light_level = self._read_light_sensor()
                else:
                    light_level = GPIO.simulate_bh1750_read()
                sensor_data["光照强度"] = light_level
            except Exception as e:
                print(f"光照传感器读取错误: {str(e)}")
                if not self.has_hardware:
                    sensor_data["光照强度"] = GPIO.simulate_bh1750_read()

            # 读取震动状态
            try:
                vibration = self._read_vibration_sensor()
                sensor_data["震动"] = vibration
                # 添加震动时间戳
                if vibration == 1:
                    sensor_data["震动时间戳"] = time.time()
            except Exception as e:
                print(f"震动传感器读取错误: {str(e)}")
                if not self.has_hardware:
                    sensor_data["震动"] = GPIO.simulate_vibration_read(self.vibration_pin)

            # 读取雨滴传感器数据
            try:
                if self.has_hardware and hasattr(self, 'rain_sensor'):
                    rain_data = self.rain_sensor.read()
                    sensor_data["雨滴原始值"] = rain_data["raw_value"]
                    sensor_data["是否有雨"] = rain_data["has_rain"]
                    sensor_data["雨量等级"] = rain_data["rain_level"]
                else:
                    # 使用模拟数据
                    rain_value = GPIO.simulate_rain_sensor_read(self.rain_pin)
                    # 根据模拟值判断是否有雨和雨量等级
                    has_rain = rain_value > 300
                    if rain_value < 100:
                        rain_level = "干燥"
                    elif rain_value < 300:
                        rain_level = "微量雨"
                    elif rain_value < 500:
                        rain_level = "小雨"
                    elif rain_value < 700:
                        rain_level = "中雨"
                    else:
                        rain_level = "大雨"
                    sensor_data["雨滴原始值"] = rain_value
                    sensor_data["是否有雨"] = has_rain
                    sensor_data["雨量等级"] = rain_level
            except Exception as e:
                print(f"雨滴传感器读取错误: {str(e)}")
                if not self.has_hardware:
                    rain_value = GPIO.simulate_rain_sensor_read(self.rain_pin)
                    sensor_data["雨滴原始值"] = rain_value
                    
            # 读取光敏电阻传感器数据
            try:
                if self.has_hardware and hasattr(self, 'light_sensor'):
                    light_data = self.light_sensor.read()
                    sensor_data["光敏原始值"] = light_data["raw_value"]
                    # 使用light_level作为光敏状态
                    if "light_level" in light_data:
                        sensor_data["光敏状态"] = light_data["light_level"]
                        sensor_data["光线等级"] = light_data["light_level"]
                else:
                    # 使用模拟数据
                    if hasattr(GPIO, 'simulate_light_sensor_read'):
                        light_value = GPIO.simulate_light_sensor_read(self.light_pin)
                        # 根据模拟值判断光线状态
                        if light_value < 200:
                            light_status = "暗"
                            light_level = "低"
                        elif light_value < 500:
                            light_status = "弱"
                            light_level = "中低"
                        elif light_value < 800:
                            light_status = "正常"
                            light_level = "中"
                        else:
                            light_status = "强"
                            light_level = "高"
                        sensor_data["光敏原始值"] = light_value
                        sensor_data["光敏状态"] = light_status
                        sensor_data["光线等级"] = light_level
            except Exception as e:
                print(f"光敏电阻传感器读取错误: {str(e)}")

            # 读取GPS数据（如果可用）
            if self.has_hardware and self.gps_connected:
                try:
                    # gps_data = self._read_gps_data()
                    # sensor_data.update(gps_data)
                    pass  # 示例代码，实际实现需补充
                except Exception as e:
                    print(f"GPS数据读取错误: {str(e)}")

            # 打印传感器数据（使用中文键名）
            print("\n===== 传感器数据 =====")
            print(f"时间戳: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(sensor_data['时间戳']))}")
            print(f"设备ID: {sensor_data['设备ID']}")
            print(f"位置: {sensor_data['位置']}")
            if '温度' in sensor_data:
                print(f"温度: {sensor_data['温度']} °C")
            if '湿度' in sensor_data:
                print(f"湿度: {sensor_data['湿度']} %")
            if '光照强度' in sensor_data:
                print(f"光照强度: {sensor_data['光照强度']} lux")
            print(f"震动状态: {'检测到震动' if sensor_data.get('震动', 0) == 1 else '无震动'}")
            # 打印雨滴传感器数据
            if '雨滴原始值' in sensor_data:
                print(f"雨滴原始值: {sensor_data['雨滴原始值']}")
                if '是否有雨' in sensor_data:
                    print(f"是否有雨: {'是' if sensor_data['是否有雨'] else '否'}")
                if '雨量等级' in sensor_data:
                    print(f"雨量等级: {sensor_data['雨量等级']}")
            
            # 打印光敏电阻传感器数据
            if '光敏原始值' in sensor_data:
                print(f"光敏原始值: {sensor_data['光敏原始值']}")
                if '光敏状态' in sensor_data:
                    print(f"光敏状态: {sensor_data['光敏状态']}")
            print("======================\n")

            self.last_data = sensor_data
            return sensor_data
        except Exception as e:
            print(f"读取传感器数据失败: {str(e)}")
            self.status = "error"
            return {"error": str(e)}


    def _read_light_sensor(self) -> float:
        """读取BH1750光照传感器数据（仅在有硬件时使用）"""
        if not self.has_hardware:
            return GPIO.simulate_bh1750_read()

        # 发送测量命令
        self.bus.write_byte(self.bh1750_address, 0x20)  # 连续高分辨率模式
        time.sleep(0.1)  # 等待测量完成

        # 读取数据
        data = self.bus.read_i2c_block_data(self.bh1750_address,0,2)
        lux = (data[0] << 8 | data[1]) / 1.2
        return round(lux, 2)

    def collect_logistics_data(self, shipment_info: Dict[str, Any] = None) -> Dict[str, Any]:
        """收集物流相关数据"""
        # 读取传感器数据
        sensor_data = self.read_sensors()

        # 如果提供了物流信息，合并数据
        if shipment_info:
            logistics_data = {
                "shipment_id": shipment_info.get("shipment_id", f"SHIP-{uuid.uuid4().hex[:6]}"),
                "product_type": shipment_info.get("product_type", "unknown"),
                "weight": shipment_info.get("weight", 0.0),
                "quantity": shipment_info.get("quantity", 0),
                "current_location": shipment_info.get("current_location", self.location),
                "status": shipment_info.get("status", "in_transit"),
                "timestamp": time.time()
            }

            # 合并传感器数据
            logistics_data.update(sensor_data)
        else:
            logistics_data = sensor_data
            # 确保即使没有提供shipment_info，也创建一个有效的物流数据
            if "shipment_id" not in logistics_data:
                logistics_data["shipment_id"] = f"SHIP-{uuid.uuid4().hex[:6]}"
            if "product_type" not in logistics_data:
                logistics_data["product_type"] = "默认产品"
            if "status" not in logistics_data:
                logistics_data["status"] = "in_transit"
            if "current_location" not in logistics_data:
                logistics_data["current_location"] = self.location

        # 生成唯一标识符
        data_id = str(uuid.uuid4())

        # 添加元数据
        processed_data = {
            "id": data_id,
            "device_id": self.device_id,
            "location": self.location,
            "timestamp": time.time(),
            "logistics_info": logistics_data,
            "data_hash": self.encryption.hash_data(str(logistics_data))
        }

        # 加密敏感信息
        encrypted_data = {
            "metadata": {
                "id": data_id,
                "device_id": self.device_id,
                "location": self.location,
                "timestamp": processed_data["timestamp"],
                "data_hash": processed_data["data_hash"]
            },
            "encrypted_content": base64.b64encode(self.encryption.encrypt_data(str(logistics_data))).decode('utf-8')
        }

        return encrypted_data

    def get_status(self) -> Dict[str, Any]:
        """获取设备状态"""
        return {
            "device_id": self.device_id,
            "location": self.location,
            "status": self.status,
            "has_hardware": self.has_hardware,
            "last_data_time": self.last_data["timestamp"] if self.last_data else None,
            "sensor_readings": self.last_data if self.last_data else {}
        }


# 测试代码
if __name__ == "__main__":
    # 创建一个简单的加密模块实例用于测试
    class SimpleEncryption:
        def hash_data(self, data):
            return hashlib.sha256(data.encode()).hexdigest()

        def encrypt_data(self, data):
            # 简化的加密实现，实际应用中应使用data_encryption.py中的DataEncryption类
            return data.encode()


    # 初始化传感器接口
    encryption = SimpleEncryption()
    sensor_interface = RaspberryPiSensorInterface("raspberry_1", "truck_123", encryption)

    # 读取传感器数据并打印
    print("读取传感器数据...")
    try:
        while True:
            try:
                data = sensor_interface.read_sensors()
                print(f"传感器数据: {data}")
                time.sleep(10)  # 数据刷新间隔设置为10秒
            except Exception as e:
                print(f"读取传感器时出错: {e}")
                time.sleep(10)  # 即使出错也使用10秒间隔
    except KeyboardInterrupt:
        print("退出程序")
        try:
            GPIO.cleanup()
        except:
            pass
        finally:
            exit()
