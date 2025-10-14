# 树莓派4B 64位实现指南 - 物流追踪系统

本文档将详细指导您如何在树莓派4B 64位系统上实现物流追踪系统的硬件部分。

## 一、所需的文件

在树莓派上运行这个物流追踪系统，您需要以下关键文件：

1. **raspberry_sensor_interface.py** - 树莓派传感器接口的核心实现，包含与硬件交互的代码
2. **requirements-pi.txt** - 树莓派环境下需要安装的Python依赖包
3. **gpio_mock.py** - 当无法使用真实硬件时的模拟模块（备用）
4. **data_encryption.py** - 数据加密模块，用于保护敏感信息
5. **pi_main.py** - 我们将创建的树莓派主程序（稍后提供代码）

## 二、硬件准备

在树莓派上运行前，您需要准备以下硬件：

1. 树莓派4B（64位系统）
2. DHT22温湿度传感器
3. BH1750光照传感器
4. 震动传感器
5. 面包板和连接线
6. 可选：GPS模块（用于位置追踪）

## 三、硬件连接

按照以下方式连接传感器：

- **DHT22温湿度传感器**：
  - VCC → 3.3V
  - GND → GND
  - DATA → GPIO4（BCM模式）

- **BH1750光照传感器**（I2C接口）：
  - VCC → 3.3V
  - GND → GND
  - SCL → GPIO3 (SCL)
  - SDA → GPIO2 (SDA)

- **震动传感器**：
  - VCC → 3.3V
  - GND → GND
  - DATA → GPIO17（BCM模式）

## 四、软件安装步骤

### 1. 准备树莓派系统

确保您的树莓派运行的是64位Raspberry Pi OS。可以通过以下命令检查：

```bash
uname -m
```

如果输出包含`aarch64`，表示您运行的是64位系统。

### 2. 启用I2C接口

BH1750传感器使用I2C接口，需要启用：

```bash
sudo raspi-config
```

在菜单中选择：
- Interface Options
- I2C
- Yes（启用I2C接口）
- 退出并重启树莓派

### 3. 安装必要的系统依赖

```bash
sudo apt-get update
sudo apt-get install -y python3-pip python3-dev python3-setuptools
```

### 4. 克隆或传输项目文件

将项目文件传输到树莓派上。可以使用SCP、Git或其他方式。

### 5. 安装Python依赖

进入项目目录，安装树莓派特定的依赖：

```bash
pip3 install -r requirements-pi.txt
```

## 五、创建树莓派主程序

创建一个名为`pi_main.py`的文件，用于在树莓派上运行系统：

```python
#!/usr/bin/env python3
import time
import json
import requests
import logging
from raspberry_sensor_interface import RaspberryPiSensorInterface
from data_encryption import DataEncryption

# 配置日志
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    filename='pi_logistics.log')
logger = logging.getLogger('pi_main')

# API配置
API_BASE_URL = "http://localhost:5001/api"
# 如果后端运行在另一台设备上，修改为对应IP
# API_BASE_URL = "http://192.168.x.x:5001/api"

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
            # 收集物流数据
            encrypted_data = self.sensor_interface.collect_logistics_data(shipment_info)
            
            # 上传数据到服务器
            response = requests.post(
                f"{API_BASE_URL}/data/sensors",
                json=encrypted_data
            )
            
            if response.status_code == 200:
                logger.info(f"数据上传成功，ID: {encrypted_data['metadata']['id']}")
                return True
            else:
                logger.error(f"数据上传失败，状态码: {response.status_code}, 响应: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"收集或上传数据时出错: {str(e)}")
            return False
    
    def run(self, interval=30):
        """运行主循环，定期收集和上传数据"""
        logger.info(f"开始运行主循环，数据收集间隔: {interval}秒")
        
        try:
            while True:
                # 收集和上传数据
                self.collect_and_upload_data()
                
                # 等待指定时间
                time.sleep(interval)
                
        except KeyboardInterrupt:
            logger.info("接收到终止信号，正在关闭系统...")
        except Exception as e:
            logger.error(f"主循环出错: {str(e)}")
        finally:
            # 清理GPIO资源
            try:
                import RPi.GPIO as GPIO
                GPIO.cleanup()
            except:
                pass
            logger.info("系统已关闭")

if __name__ == "__main__":
    # 创建并运行系统
    # 修改device_id和location为您的实际信息
    system = RaspberryPiLogisticsSystem(
        device_id="rpi_4b_001",
        location="truck_101"
    )
    
    # 运行主循环，每30秒收集一次数据
    system.run(interval=30)
```

## 六、修改后端API接收传感器数据

在`app.py`中添加一个新的API端点，用于接收树莓派上传的传感器数据：

```python
@app.route('/api/data/sensors', methods=['POST'])
def receive_sensor_data():
    """接收来自树莓派的传感器数据"""
    try:
        data = request.json
        
        # 解密数据
        decrypted_data = encryption.decrypt_data(data['encrypted_content'])
        logistics_info = json.loads(decrypted_data)
        
        # 验证数据哈希
        if encryption.hash_data(str(logistics_info)) != data['metadata']['data_hash']:
            return jsonify({'error': '数据完整性验证失败'}), 400
        
        # 保存数据到区块链
        blockchain.add_transaction({
            'id': data['metadata']['id'],
            'device_id': data['metadata']['device_id'],
            'location': data['metadata']['location'],
            'timestamp': data['metadata']['timestamp'],
            'data': logistics_info,
            'data_hash': data['metadata']['data_hash']
        })
        
        # 更新物流数据管理器
        if 'shipment_id' in logistics_info:
            data_manager.update_shipment_status(
                logistics_info['shipment_id'],
                logistics_info.get('status', 'in_transit'),
                logistics_info.get('current_location', data['metadata']['location'])
            )
        
        return jsonify({'success': True, 'message': '数据接收成功', 'id': data['metadata']['id']})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

## 七、运行系统

### 1. 启动后端服务

在您的计算机或服务器上启动后端API服务：

```bash
python app.py
```

### 2. 启动树莓派客户端

在树莓派上运行：

```bash
python3 pi_main.py
```

## 八、常见问题与故障排除

### 1. 传感器读取错误
- 检查硬件连接是否正确
- 确保传感器与树莓派兼容
- 查看日志文件`pi_logistics.log`获取详细错误信息

### 2. 无法连接到API
- 确保网络连接正常
- 检查API_BASE_URL配置是否正确
- 确认后端服务正在运行

### 3. I2C设备未检测到
- 运行`sudo i2cdetect -y 1`检查I2C设备
- 确保BH1750传感器正确连接
- 确认I2C接口已启用

## 九、扩展功能

### 添加GPS模块
如果您有GPS模块，可以在`RaspberryPiSensorInterface`类中添加GPS支持：

```python
def _read_gps_data(self):
    """读取GPS数据"""
    # 根据您使用的GPS模块调整此代码
    # 这里只是一个示例框架
    try:
        # 使用pynmea2或其他GPS库读取数据
        # 示例代码
        return {
            "latitude": 0.0,  # 实际值需要从GPS模块读取
            "longitude": 0.0,
            "altitude": 0.0,
            "speed": 0.0
        }
    except Exception as e:
        print(f"读取GPS数据失败: {str(e)}")
        return None
```

### 增加电池监控
如果您的系统是移动的，可以添加电池监控：

```python
def read_battery_status(self):
    """读取电池状态"""
    # 使用ADC读取电池电压
    # 示例代码
    return {
        "voltage": 4.2,  # 实际值需要从ADC读取
        "percentage": 100
    }
```

---

通过以上步骤，您应该能够在树莓派4B 64位系统上成功运行物流追踪系统，并将真实传感器数据集成到整个系统中。如有任何问题，请参考日志文件或根据错误信息进行调试。