import time
import platform
import logging
from typing import Dict, Optional

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('LightSensor')

# 根据运行平台选择导入GPIO模块
try:
    if platform.system() == 'Linux':
        # 在树莓派上使用实际的RPi.GPIO
        import RPi.GPIO as GPIO
        HAS_RPI_GPIO = True
    else:
        # 在Windows等其他平台上使用模拟模块
        import gpio_mock as GPIO
        HAS_RPI_GPIO = False
except ImportError:
    # 如果都导入失败，使用模拟模块
    import gpio_mock as GPIO
    HAS_RPI_GPIO = False
    logger.warning("无法导入RPi.GPIO，将使用模拟模式")


class LightSensor:
    """
    光敏电阻传感器4针模块类
    支持数字信号和模拟信号读取模式
    """
    
    def __init__(self, pin: int = 18, has_hardware: bool = True, 
                 threshold_dark: int = 300, threshold_dim: int = 500, threshold_bright: int = 700):
        """
        初始化光敏电阻传感器
        
        参数:
            pin: 传感器连接的GPIO引脚（BCM编号）
            has_hardware: 是否有实际硬件（False时使用模拟数据）
            threshold_dark: 黑暗阈值（低于此值视为黑暗）
            threshold_dim: 昏暗阈值（低于此值视为昏暗）
            threshold_bright: 明亮阈值（高于此值视为明亮）
        """
        self.pin = pin
        self.has_hardware = has_hardware and HAS_RPI_GPIO
        self.threshold_dark = threshold_dark
        self.threshold_dim = threshold_dim
        self.threshold_bright = threshold_bright
        
        # 如果有硬件，初始化GPIO
        if self.has_hardware:
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(self.pin, GPIO.IN)  # 使用默认模式，不设置上下拉电阻
            logger.info(f"光敏电阻传感器已初始化，引脚: {self.pin}")
            logger.debug(f"当前阈值设置 - 黑暗: {threshold_dark}, 昏暗: {threshold_dim}, 明亮: {threshold_bright}")
        else:
            logger.info("使用模拟模式，未初始化实际GPIO")
            logger.debug(f"模拟模式阈值设置 - 黑暗: {threshold_dark}, 昏暗: {threshold_dim}, 明亮: {threshold_bright}")
    
    def read(self) -> Dict:
        """
        读取传感器数据
        
        返回:
            包含时间戳、原始值、光线等级的字典
        """
        try:
            timestamp = time.time()
            
            if self.has_hardware:
                # 实际硬件模式：读取数字信号
                # 简化版本：直接读取GPIO值并反向映射
                raw_gpio_value = GPIO.input(self.pin)
                
                # 反向映射：直接将GPIO值反转
                # 如果GPIO为1（高电平），视为黑暗
                # 如果GPIO为0（低电平），视为明亮
                if raw_gpio_value == 1:
                    raw_value = 200  # 黑暗值
                else:
                    raw_value = 1023  # 明亮值
                    
                logger.debug(f"硬件模式 - 原始GPIO值: {raw_gpio_value}, 映射值: {raw_value}")
            else:
                # 模拟模式：使用模拟函数生成数据
                raw_value = GPIO.simulate_light_sensor_read(self.pin)
            
            # 判断光线等级
            light_level = self._determine_light_level(raw_value)
            
            return {
                'timestamp': timestamp,
                'raw_value': raw_value,
                'raw_gpio': raw_gpio_value if self.has_hardware else None,
                'light_level': light_level
            }
            
        except Exception as e:
            logger.error(f"读取传感器时出错: {e}")
            # 出错时返回模拟数据作为后备
            return self._get_fallback_data()
    
    def _determine_light_level(self, value: int) -> str:
        """
        根据传感器原始值确定光线等级
        
        参数:
            value: 传感器读取的原始值
            
        返回:
            光线等级的字符串表示
        """
        if value < self.threshold_dark:
            return "黑暗"
        elif value < self.threshold_dim:
            return "昏暗"
        elif value < self.threshold_bright:
            return "正常"
        else:
            return "明亮"
    
    def _get_fallback_data(self) -> Dict:
        """
        获取备用数据（当读取失败时）
        """
        timestamp = time.time()
        raw_value = GPIO.simulate_light_sensor_read(self.pin)
        light_level = self._determine_light_level(raw_value)
        
        return {
            'timestamp': timestamp,
            'raw_value': raw_value,
            'light_level': light_level,
            'error': True
        }
    
    def cleanup(self):
        """
        清理GPIO资源
        """
        if self.has_hardware:
            GPIO.cleanup(self.pin)
            logger.info("光敏电阻传感器GPIO已清理")


# 如果作为主程序运行，则执行测试
if __name__ == "__main__":
    print("开始测试光敏电阻传感器...")
    
    # 创建传感器实例，使用模拟模式
    sensor = LightSensor(pin=18, has_hardware=False)
    
    try:
        while True:
            data = sensor.read()
            print(f"时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(data['timestamp']))}")
            print(f"原始值: {data['raw_value']}")
            print(f"光线等级: {data['light_level']}")
            print("-" * 30)
            
            # 等待2秒再进行下一次读取
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n测试结束")
    finally:
        sensor.cleanup()