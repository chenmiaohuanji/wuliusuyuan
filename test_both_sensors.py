#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试大面积雨滴模块(GPIO25)和光敏电阻传感器(GPIO18)功能的脚本
"""

import time
import platform
import hashlib

# 根据平台选择GPIO模块
if platform.system() == 'Linux':
    try:
        import RPi.GPIO as GPIO
        print("RPi.GPIO导入成功")
        HAS_HARDWARE = True
    except ImportError:
        print("警告：无法导入树莓派硬件库，将使用模拟模式")
        import gpio_mock as GPIO
        HAS_HARDWARE = False
else:
    # 在Windows环境中使用模拟模块
    import gpio_mock as GPIO
    HAS_HARDWARE = False

class SimpleEncryption:
    """简单的加密模块用于测试"""
    def hash_data(self, data):
        return hashlib.sha256(data.encode()).hexdigest()

    def encrypt_data(self, data):
        # 简化的加密实现
        return data.encode()

def main():
    """主函数"""
    print("大面积雨滴模块和光敏电阻传感器测试程序")
    print(f"运行模式: {'硬件模式' if HAS_HARDWARE else '模拟模式'}")
    print("雨滴传感器引脚: GPIO25")
    print("光敏电阻传感器引脚: GPIO18")
    print("-" * 50)
    
    # 初始化GPIO
    GPIO.setmode(GPIO.BCM)
    
    # 引脚定义
    RAIN_PIN = 25
    LIGHT_PIN = 18
    
    # 设置引脚为输入模式
    GPIO.setup(RAIN_PIN, GPIO.IN)
    GPIO.setup(LIGHT_PIN, GPIO.IN)
    
    try:
        # 导入传感器类（如果需要）
        rain_sensor = None
        light_sensor = None
        
        if HAS_HARDWARE:
            try:
                from rain_sensor import RainSensor
                rain_sensor = RainSensor(pin=RAIN_PIN, has_hardware=True)
                print("雨滴传感器初始化成功")
            except Exception as e:
                print(f"雨滴传感器初始化失败: {str(e)}")
                
            try:
                from light_sensor import LightSensor
                light_sensor = LightSensor(pin=LIGHT_PIN, has_hardware=True)
                print("光敏电阻传感器初始化成功")
            except Exception as e:
                print(f"光敏电阻传感器初始化失败: {str(e)}")
        
        print("开始读取传感器数据... (按Ctrl+C退出)")
        
        while True:
            print("\n--- 传感器数据读取 ---")
            
            # 读取雨滴传感器数据
            try:
                if HAS_HARDWARE and rain_sensor:
                    rain_data = rain_sensor.read()
                    print(f"雨滴传感器 - 原始值: {rain_data['raw_value']}")
                    print(f"雨滴传感器 - 是否有雨: {'是' if rain_data['has_rain'] else '否'}")
                    print(f"雨滴传感器 - 雨量等级: {rain_data['rain_level']}")
                else:
                    # 使用模拟数据
                    if hasattr(GPIO, 'simulate_rain_sensor_read'):
                        rain_value = GPIO.simulate_rain_sensor_read(RAIN_PIN)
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
                        print(f"雨滴传感器(模拟) - 原始值: {rain_value}")
                        print(f"雨滴传感器(模拟) - 是否有雨: {'是' if has_rain else '否'}")
                        print(f"雨滴传感器(模拟) - 雨量等级: {rain_level}")
            except Exception as e:
                print(f"读取雨滴传感器数据失败: {str(e)}")
            
            # 读取光敏电阻传感器数据
            try:
                if HAS_HARDWARE and light_sensor:
                    light_data = light_sensor.read()
                    print(f"光敏电阻传感器 - 原始值: {light_data['raw_value']}")
                    if 'light_level' in light_data:
                        print(f"光敏电阻传感器 - 光线等级: {light_data['light_level']}")
                else:
                    # 使用模拟数据
                    if hasattr(GPIO, 'simulate_light_sensor_read'):
                        light_value = GPIO.simulate_light_sensor_read(LIGHT_PIN)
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
                        print(f"光敏电阻传感器(模拟) - 原始值: {light_value}")
                        print(f"光敏电阻传感器(模拟) - 状态: {light_status}")
                        print(f"光敏电阻传感器(模拟) - 光线等级: {light_level}")
            except Exception as e:
                print(f"读取光敏电阻传感器数据失败: {str(e)}")
            
            # 等待2秒再进行下一次读取
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n退出测试程序")
    finally:
        # 清理GPIO资源
        try:
            GPIO.cleanup()
            print("GPIO资源已清理")
        except:
            pass

if __name__ == "__main__":
    main()