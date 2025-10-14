import RPi.GPIO as GPIO
import time
import platform
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('RainSensor')

# 根据运行平台选择导入模块
if platform.system() == 'Linux':
    try:
        import RPi.GPIO as GPIO
    except ImportError:
        logger.warning("无法导入RPi.GPIO，使用模拟模式")
        import gpio_mock as GPIO
else:
    # 在Windows环境中导入我们的模拟模块
    import gpio_mock as GPIO


class RainSensor:
    """
    大面积雨滴传感器类
    用于读取雨滴传感器的模拟值，并提供相关的功能
    """
    
    def __init__(self, pin, adc_channel=None, has_hardware=True):
        """
        初始化雨滴传感器
        
        参数:
            pin: GPIO引脚号（BCM模式）
            adc_channel: 可选，如果使用ADC芯片，指定通道号
            has_hardware: 是否有实际硬件连接
        """
        self.pin = pin
        self.adc_channel = adc_channel
        self.has_hardware = has_hardware
        self.last_reading = 0
        self.last_timestamp = 0
        self.rain_threshold = 300  # 默认雨滴阈值（可以根据实际情况调整）
        
        # 初始化GPIO
        if self.has_hardware:
            try:
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(self.pin, GPIO.IN)
                logger.info(f"雨滴传感器已初始化在GPIO {pin}")
            except Exception as e:
                logger.error(f"雨滴传感器初始化失败: {str(e)}")
                self.has_hardware = False
        else:
            logger.info("雨滴传感器在模拟模式下初始化")
    
    def read_raw(self):
        """
        读取传感器原始值
        
        返回:
            int: 传感器原始值（0-1023）
        """
        try:
            if self.has_hardware:
                # 实际硬件读取
                # 注意：GPIO只能读取数字值，如果要读取模拟值，需要使用ADC芯片
                # 这里我们假设使用的是数字模式的雨滴传感器
                # 或者连接了ADC芯片进行模数转换
                
                if self.adc_channel is not None:
                    # 如果有ADC通道，使用ADC读取模拟值
                    # 这里需要根据实际使用的ADC芯片进行相应的实现
                    # 以下是一个示例，实际使用时需要修改
                    # value = self._read_adc(self.adc_channel)
                    # 由于没有具体的ADC实现，这里暂时返回一个模拟值
                    logger.warning("ADC通道已指定，但没有ADC实现，返回模拟值")
                    return GPIO.input(self.pin) * 1023
                else:
                    # 直接读取GPIO数字值
                    # 尝试正向映射：GPIO=1 -> 有雨，GPIO=0 -> 干燥
                    # 为了与模拟值范围一致，我们将其映射到1023或0
                    gpio_value = GPIO.input(self.pin)
                    raw_value = gpio_value * 1023  # 正向映射
                    logger.info(f"雨滴传感器GPIO原始值: {gpio_value}, 映射后值: {raw_value}")
                    return raw_value
            else:
                # 模拟模式，使用gpio_mock中的模拟函数
                return GPIO.simulate_rain_sensor_read(self.pin)
        except Exception as e:
            logger.error(f"读取雨滴传感器原始值失败: {str(e)}")
            return 0
    
    def read(self):
        """
        读取雨滴传感器数据，并更新状态
        
        返回:
            dict: 包含雨滴传感器数据的字典
        """
        try:
            raw_value = self.read_raw()
            timestamp = time.time()
            
            # 更新最后一次读数
            self.last_reading = raw_value
            self.last_timestamp = timestamp
            
            # 判断是否有雨
            has_rain = raw_value > self.rain_threshold
            
            # 根据读数判断雨量等级
            if raw_value < 100:
                rain_level = "干燥"
            elif raw_value < 300:
                rain_level = "微量雨"
            elif raw_value < 500:
                rain_level = "小雨"
            elif raw_value < 700:
                rain_level = "中雨"
            else:
                rain_level = "大雨"
            
            # 尝试读取原始GPIO值
            try:
                if self.has_hardware:
                    raw_gpio = GPIO.input(self.pin)
                else:
                    raw_gpio = None
            except:
                raw_gpio = None
            
            return {
                "raw_value": raw_value,
                "raw_gpio": raw_gpio,
                "has_rain": has_rain,
                "rain_level": rain_level,
                "timestamp": timestamp
            }
        except Exception as e:
            logger.error(f"读取雨滴传感器数据失败: {str(e)}")
            return {
                "raw_value": 0,
                "has_rain": False,
                "rain_level": "未知",
                "timestamp": time.time(),
                "error": str(e)
            }
    
    def set_threshold(self, threshold):
        """
        设置雨滴检测阈值
        
        参数:
            threshold: 雨滴检测阈值（0-1023）
        """
        if 0 <= threshold <= 1023:
            self.rain_threshold = threshold
            logger.info(f"雨滴检测阈值已设置为: {threshold}")
        else:
            logger.warning(f"无效的阈值: {threshold}，必须在0-1023范围内")
    
    def get_threshold(self):
        """
        获取当前雨滴检测阈值
        
        返回:
            int: 当前雨滴检测阈值
        """
        return self.rain_threshold
    
    def cleanup(self):
        """
        清理GPIO资源
        """
        try:
            if self.has_hardware:
                GPIO.cleanup(self.pin)
                logger.info("雨滴传感器GPIO资源已清理")
        except Exception as e:
            logger.error(f"清理雨滴传感器GPIO资源失败: {str(e)}")
    
    def _read_adc(self, channel):
        """
        读取ADC值（需要根据实际使用的ADC芯片实现）
        这里只是一个示例框架
        
        参数:
            channel: ADC通道号
            
        返回:
            int: ADC读取值（0-1023）
        """
        # 实际使用时，需要根据具体的ADC芯片进行实现
        # 例如，对于MCP3008，可以使用spidev库
        logger.warning("ADC读取函数未实现，返回默认值")
        return 0


def main():
    """
    测试雨滴传感器的主函数
    """
    # 创建雨滴传感器实例
    # 假设连接在GPIO17上
    rain_sensor = RainSensor(pin=17, has_hardware=False)  # 设为False以便在无硬件环境下测试
    
    print("开始测试雨滴传感器（按Ctrl+C退出）...")
    
    try:
        while True:
            # 读取传感器数据
            data = rain_sensor.read()
            
            # 打印数据
            print(f"时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(data['timestamp']))}")
            print(f"原始值: {data['raw_value']}")
            print(f"是否有雨: {'是' if data['has_rain'] else '否'}")
            print(f"雨量等级: {data['rain_level']}")
            print("-" * 30)
            
            # 等待2秒
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n测试结束")
    finally:
        # 清理资源
        rain_sensor.cleanup()


if __name__ == "__main__":
    main()