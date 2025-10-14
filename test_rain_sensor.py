import time
import platform

# 根据运行平台选择导入模块
if platform.system() == 'Linux':
    try:
        import RPi.GPIO as GPIO
        print("RPi.GPIO导入成功")
    except ImportError:
        print("无法导入RPi.GPIO，使用模拟模式")
        import gpio_mock as GPIO
else:
    # 在Windows环境中导入模拟模块
    import gpio_mock as GPIO

# 导入雨滴传感器类
from rain_sensor import RainSensor


def main():
    """
    测试雨滴传感器的主函数
    """
    print("开始测试大面积雨滴传感器（按Ctrl+C退出）...")
    print("注意：当前在模拟模式下运行")
    
    # 创建雨滴传感器实例
    # 假设连接在GPIO25上
    # 设置has_hardware=False以便在无硬件环境下测试
    rain_sensor = RainSensor(pin=25, has_hardware=False)
    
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
            
            # 等待2秒再进行下一次读取
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n测试结束")
    finally:
        # 清理资源
        rain_sensor.cleanup()


if __name__ == "__main__":
    main()