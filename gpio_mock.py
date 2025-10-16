# GPIO模拟模块，用于在非树莓派环境（如Windows）中模拟RPi.GPIO功能
import time
import random
import logging
from typing import Dict, List, Optional, Callable

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('GPIO_MOCK')

# 模拟GPIO模式
BCM = 11
BOARD = 10
OUT = 0
IN = 1
HIGH = 1
LOW = 0

# 模拟引脚状态
_pins: Dict[int, Dict] = {}
_callbacks: Dict[int, List[Callable]] = {}
_mode = None


def setmode(mode: int) -> None:
    """设置GPIO编号模式"""
    global _mode
    _mode = mode
    logger.info(f"GPIO模式已设置为: {'BCM' if mode == BCM else 'BOARD'}")


def setup(pin: int, direction: int, initial: Optional[int] = None) -> None:
    """初始化GPIO引脚"""
    if pin not in _pins:
        _pins[pin] = {
            'direction': direction,
            'value': initial if initial is not None else (LOW if direction == OUT else 0)
        }
        logger.info(f"GPIO {pin} 已设置为 {'输出' if direction == OUT else '输入'}，初始值: {initial}")
    else:
        logger.warning(f"GPIO {pin} 已初始化，跳过setup")


def output(pin: int, value: int) -> None:
    """设置输出引脚的值"""
    if pin in _pins and _pins[pin]['direction'] == OUT:
        _pins[pin]['value'] = value
        logger.debug(f"GPIO {pin} 输出设置为: {'HIGH' if value == HIGH else 'LOW'}")
    else:
        logger.error(f"GPIO {pin} 未初始化或不是输出模式")


def input(pin: int) -> int:
    """读取输入引脚的值"""
    if pin in _pins and _pins[pin]['direction'] == IN:
        # 模拟随机输入变化
        if random.random() < 0.05:  # 5%的概率值会变化
            current_value = _pins[pin]['value']
            _pins[pin]['value'] = HIGH if current_value == LOW else LOW
            logger.debug(f"GPIO {pin} 输入随机变化为: {'HIGH' if _pins[pin]['value'] == HIGH else 'LOW'}")
        return _pins[pin]['value']
    else:
        logger.error(f"GPIO {pin} 未初始化或不是输入模式")
        return LOW


def add_event_detect(pin: int, edge: str, callback: Optional[Callable] = None, bouncetime: Optional[int] = None) -> None:
    """添加事件检测"""
    if pin in _pins:
        if pin not in _callbacks:
            _callbacks[pin] = []
        if callback and callback not in _callbacks[pin]:
            _callbacks[pin].append(callback)
            logger.info(f"GPIO {pin} 事件检测已添加，边缘: {edge}, 去抖时间: {bouncetime}")
    else:
        logger.error(f"GPIO {pin} 未初始化")


def remove_event_detect(pin: int) -> None:
    """移除事件检测"""
    if pin in _callbacks:
        del _callbacks[pin]
        logger.info(f"GPIO {pin} 事件检测已移除")


def cleanup(pin: Optional[int] = None) -> None:
    """清理GPIO资源"""
    if pin is None:
        # 清理所有引脚
        _pins.clear()
        _callbacks.clear()
        logger.info("所有GPIO引脚已清理")
    elif pin in _pins:
        # 清理指定引脚
        if pin in _callbacks:
            del _callbacks[pin]
        del _pins[pin]
        logger.info(f"GPIO {pin} 已清理")


def gpio_function(pin: int) -> int:
    """返回GPIO引脚的功能"""
    if pin in _pins:
        return _pins[pin]['direction']
    return -1

# 模拟传感器数据生成函数
def simulate_dht22_read(pin: int) -> Dict[str, float]:
    """模拟读取DHT22温湿度传感器数据"""
    logger.info(f"模拟读取DHT22传感器数据 (引脚: {pin})")
    # 生成合理范围内的随机温度和湿度
    temperature = round(random.uniform(10.0, 30.0), 1)
    humidity = round(random.uniform(30.0, 70.0), 1)
    
    # 随机添加少量异常值
    if random.random() < 0.02:
        temperature = round(random.uniform(-10.0, 50.0), 1)
        humidity = round(random.uniform(0.0, 100.0), 1)
        logger.warning(f"生成DHT22异常数据 - 温度: {temperature}°C, 湿度: {humidity}%")
    
    return {
        '温度': temperature,
        '湿度': humidity,
        '时间戳': time.time()
    }

def simulate_bh1750_read() -> float:
    """模拟读取BH1750光照传感器数据"""
    logger.info("模拟读取BH1750光照传感器数据")
    # 生成合理范围内的随机光照强度
    light_level = round(random.uniform(10.0, 1000.0), 1)
    return light_level

def simulate_vibration_read(pin: int) -> int:
    """模拟读取震动传感器数据"""
    logger.info(f"模拟读取震动传感器数据 (引脚: {pin})")
    # 随机生成震动状态（0: 无震动, 1: 有震动）
    return 1 if random.random() < 0.3 else 0  # 30%的概率检测到震动

def simulate_light_sensor_read(pin: int) -> int:
    """模拟读取光敏电阻传感器数据"""
    logger.info(f"模拟读取光敏电阻传感器数据 (引脚: {pin})")
    # 模拟光敏电阻传感器读数（0-1023），根据环境光线变化
    # 0: 黑暗，1023: 强光
    light_condition = random.choices(['dark', 'dim', 'normal', 'bright', 'very_bright'], 
                                  weights=[0.1, 0.2, 0.4, 0.2, 0.1], k=1)[0]
    
    if light_condition == 'dark':
        # 黑暗环境：低读数
        return round(random.uniform(0, 200))
    elif light_condition == 'dim':
        # 昏暗环境：较低读数
        return round(random.uniform(200, 400))
    elif light_condition == 'normal':
        # 正常光线：中等读数
        return round(random.uniform(400, 600))
    elif light_condition == 'bright':
        # 明亮环境：较高读数
        return round(random.uniform(600, 800))
    else:  # very_bright
        # 强光环境：高读数
        return round(random.uniform(800, 1023))

def simulate_rain_sensor_read(pin: int) -> int:
    """模拟读取大面积雨滴传感器数据"""
    logger.info(f"模拟读取雨滴传感器数据 (引脚: {pin})")
    # 模拟雨滴传感器读数（0-1023），根据天气状况变化
    # 0: 干燥，1023: 完全浸泡在水中
    # 晴天：大部分时间干燥
    # 多云：有小概率检测到少量雨水
    # 雨天：高概率检测到雨水
    weather = random.choices(['sunny', 'cloudy', 'rainy'], weights=[0.5, 0.3, 0.2], k=1)[0]
    
    if weather == 'sunny':
        # 晴天：干燥或微量雨水
        return round(random.uniform(0, 200)) if random.random() < 0.9 else round(random.uniform(200, 500))
    elif weather == 'cloudy':
        # 多云：可能有少量雨水
        return round(random.uniform(0, 300)) if random.random() < 0.6 else round(random.uniform(300, 600))
    else:  # rainy
        # 雨天：较多雨水
        return round(random.uniform(400, 1023)) if random.random() < 0.8 else round(random.uniform(0, 400))

# 导出所有函数和常量
__all__ = [
    'BCM', 'BOARD', 'OUT', 'IN', 'HIGH', 'LOW',
    'setmode', 'setup', 'output', 'input',
    'add_event_detect', 'remove_event_detect', 'cleanup',
    'gpio_function',
    'simulate_dht22_read', 'simulate_bh1750_read', 'simulate_vibration_read', 
    'simulate_light_sensor_read', 'simulate_rain_sensor_read'
]
