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

# 导入光敏电阻传感器类
from light_sensor import LightSensor


def main():
    """
    测试光敏电阻传感器的主函数
    """
    print("开始测试光敏电阻传感器（按Ctrl+C退出）...")
    print("注意：当前在模拟模式下运行")
    
    # 创建光敏电阻传感器实例
    # 假设连接在GPIO18上
    # 设置has_hardware=False以便在无硬件环境下测试
    light_sensor = LightSensor(pin=18, has_hardware=False)
    
    try:
        while True:
            # 读取传感器数据
            data = light_sensor.read()
            
            # 打印数据
            print(f"时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(data['timestamp']))}")
            print(f"原始值: {data['raw_value']}")
            print(f"光线等级: {data['light_level']}")
            print("-" * 30)
            
            # 等待2秒再进行下一次读取
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n测试结束")
    finally:
        # 清理资源
        light_sensor.cleanup()


if __name__ == "__main__":
    main()