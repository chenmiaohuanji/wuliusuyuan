#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
雨滴传感器直接测试脚本
用于验证雨滴传感器的信号反转映射逻辑
"""

import time
import platform
from datetime import datetime

def test_rain_sensor():
    """测试雨滴传感器的信号映射逻辑"""
    print("\n=== 雨滴传感器直接测试 ===")
    print(f"运行环境: {platform.system()}")
    print("当前逻辑: GPIO=1 -> 干燥, GPIO=0 -> 有雨")
    print("=" * 50)
    
    # 导入传感器模块
    try:
        from rain_sensor import RainSensor
        print("✅ 成功导入RainSensor类")
    except ImportError as e:
        print(f"❌ 导入RainSensor失败: {str(e)}")
        return
    
    # 创建设置GPIO引脚
    pin = 17  # 默认使用GPIO17，可根据实际连接修改
    has_hardware = platform.system() == 'Linux'
    
    # 创建传感器实例
    sensor = RainSensor(pin=pin, has_hardware=has_hardware)
    
    print(f"传感器配置: 硬件模式={'✅' if sensor.has_hardware else '❌'}")
    print(f"GPIO引脚: {sensor.pin}")
    print(f"当前阈值: {sensor.get_threshold()}")
    print("映射逻辑: 高电平(1) -> 干燥, 低电平(0) -> 有雨")
    print("=" * 50)
    
    print("\n测试步骤:")
    print("1. 观察传感器干燥状态下的读数")
    print("2. 用少量水滴到传感器上，观察读数变化")
    print("3. 擦除水滴，观察读数是否恢复")
    print("\n按Enter键开始测试...")
    input()
    
    # 尝试降低阈值以增加灵敏度（可根据需要调整）
    sensor.set_threshold(200)
    print(f"\n测试中阈值已设置为: {sensor.get_threshold()}")
    print("=" * 50)
    print("时间      原始GPIO  映射值  有雨  雨量等级")
    print("=" * 50)
    
    # 获取GPIO模块以便读取原始值
    try:
        if sensor.has_hardware:
            if platform.system() == 'Linux':
                import RPi.GPIO as GPIO
            else:
                import gpio_mock as GPIO
            GPIO.setmode(GPIO.BCM)
            print("GPIO模块已准备好读取原始值")
        else:
            print("模拟模式，不显示原始GPIO值")
    except:
        print("无法获取GPIO原始值")
    
    try:
        for i in range(30):  # 测试30次，每次1秒
            # 尝试读取原始GPIO值（如果可能）
            try:
                if sensor.has_hardware:
                    raw_gpio = GPIO.input(pin)
                else:
                    raw_gpio = "模拟"
            except:
                raw_gpio = "N/A"
            
            # 读取传感器数据
            data = sensor.read()
            timestamp = datetime.now().strftime('%H:%M:%S')
            raw_value = data['raw_value']
            has_rain = data['has_rain']
            rain_level = data['rain_level']
            raw_gpio = data.get('raw_gpio', 'N/A')  # 获取原始GPIO值
            
            # 根据GPIO值显示不同的状态标记
            if raw_gpio == 1:
                gpio_status = "🔴 GPIO=1 (干燥)"
            elif raw_gpio == 0:
                gpio_status = "🟢 GPIO=0 (有雨)"
            else:
                gpio_status = f"⚪ GPIO={raw_gpio}"
            
            print(f"{timestamp}    {raw_gpio}       {raw_value:4d}   {'✅' if has_rain else '❌'}   {rain_level:4s}")
            
            # 每10次提示一次
            if (i+1) % 10 == 0:
                if i+1 == 10:
                    print(f"\n[提示] 第1阶段 - 在传感器上滴水")
                elif i+1 == 20:
                    print(f"\n[提示] 第2阶段 - 擦掉水滴，恢复干燥状态")
                else:
                    print(f"\n[提示] 第3阶段 - 测试结束")
                print("=" * 50)
            
            time.sleep(1)
        
        print("\n" + "=" * 50)
        print("📋 测试完成")
        print("\n结论:")
        print("- 如果滴水时GPIO值变为0且显示'有雨'，则反向映射正常")
        print("- 如果始终显示'无雨'，可能需要检查硬件连接或调整传感器灵敏度")
        print("\n注意事项:")
        print("1. 请确保传感器完全干燥后再开始测试")
        print("2. 水滴不宜过多，以免损坏传感器")
        print("3. 部分雨滴传感器有可调电位器，可以调整灵敏度")
        print("4. 测试后请及时将传感器擦干")
        
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
    finally:
        try:
            sensor.cleanup()
            print("\n传感器资源已清理")
        except:
            pass

def main():
    test_rain_sensor()

if __name__ == "__main__":
    main()