#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
雨滴传感器简单测试脚本
用于直接观察GPIO值与检测结果的对应关系
"""

import time
import platform
from datetime import datetime

def simple_test_rain_sensor():
    """简单测试雨滴传感器"""
    print("\n=== 雨滴传感器简单测试 ===")
    print(f"运行环境: {platform.system()}")
    print("更新频率: 1秒/次")
    print("按 Ctrl+C 停止测试")
    print("=" * 50)
    
    # 导入必要的模块
    try:
        from rain_sensor import RainSensor
        print("✅ 成功导入RainSensor类")
        
        # 根据平台导入GPIO模块
        if platform.system() == 'Linux':
            import RPi.GPIO as GPIO
        else:
            import gpio_mock as GPIO
        print("✅ 成功导入GPIO模块")
    except ImportError as e:
        print(f"❌ 导入模块失败: {str(e)}")
        return
    
    # 配置参数
    pin = 17  # 默认使用GPIO17
    has_hardware = platform.system() == 'Linux'
    
    # 创建传感器实例
    sensor = RainSensor(pin=pin, has_hardware=has_hardware)
    
    # 设置较低的阈值以提高灵敏度
    sensor.set_threshold(200)
    print(f"\n传感器配置:")
    print(f"- 引脚: GPIO {pin}")
    print(f"- 阈值: {sensor.get_threshold()}")
    print(f"- 映射逻辑: GPIO=1 -> 有雨, GPIO=0 -> 干燥")
    print("\n测试说明:")
    print("1. 观察传感器在干燥状态下的读数")
    print("2. 用少量水滴到传感器上，观察读数变化")
    print("3. 擦除水滴，观察读数是否恢复")
    
    print("\n" + "=" * 50)
    print("时间      原始GPIO  映射值  有雨  雨量等级")
    print("=" * 50)
    
    try:
        while True:
            # 直接读取GPIO原始值
            try:
                if has_hardware:
                    gpio_value = GPIO.input(pin)
                else:
                    gpio_value = "模拟"
            except Exception as e:
                gpio_value = f"错误: {str(e)}"
            
            # 读取传感器数据
            data = sensor.read()
            timestamp = datetime.now().strftime('%H:%M:%S')
            raw_value = data['raw_value']
            has_rain = data['has_rain']
            rain_level = data['rain_level']
            
            # 打印数据
            print(f"{timestamp}    {gpio_value}       {raw_value:4d}   {'✅' if has_rain else '❌'}   {rain_level:4s}")
            
            # 检测异常状态并提示
            if has_hardware and isinstance(gpio_value, int):
                if gpio_value == 0 and has_rain:
                    print("   [提示] GPIO=0被检测为'有雨'，请检查映射逻辑")
                elif gpio_value == 1 and not has_rain:
                    print("   [提示] GPIO=1被检测为'无雨'，请检查映射逻辑和阈值")
            
            # 等待1秒
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n🛑 测试已停止")
    finally:
        try:
            sensor.cleanup()
            print("\n传感器资源已清理")
        except:
            pass
    
    print("\n" + "=" * 50)
    print("📋 问题排查")
    print("\n如果传感器行为异常，请尝试以下操作:")
    print("1. 调整传感器上的电位器（如果有）")
    print("2. 检查接线是否牢固")
    print("3. 确保使用足够的水分测试传感器")
    print("4. 根据实际GPIO值修改映射逻辑")

def main():
    simple_test_rain_sensor()

if __name__ == "__main__":
    main()