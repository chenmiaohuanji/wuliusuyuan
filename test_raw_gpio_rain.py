#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
雨滴传感器GPIO原始值测试脚本
用于直接验证GPIO读取值，不经过任何映射处理
"""

import time
import platform
from datetime import datetime

def test_raw_gpio_rain():
    """直接测试雨滴传感器的GPIO原始值"""
    print("\n=== 雨滴传感器GPIO原始值测试 ===")
    print(f"运行环境: {platform.system()}")
    print("此脚本直接读取GPIO原始值，不进行任何映射处理")
    print("=" * 50)
    
    # GPIO引脚设置
    pin = 17  # 默认使用GPIO17，可根据实际连接修改
    
    # 尝试导入GPIO模块
    try:
        if platform.system() == 'Linux':
            import RPi.GPIO as GPIO
        else:
            import gpio_mock as GPIO
        print("✅ 成功导入GPIO模块")
    except ImportError as e:
        print(f"❌ 导入GPIO模块失败: {str(e)}")
        print("请确保您在支持GPIO的环境中运行此脚本")
        return
    
    # 初始化GPIO
    try:
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(pin, GPIO.IN)
        print(f"✅ GPIO {pin} 已设置为输入模式")
    except Exception as e:
        print(f"❌ GPIO初始化失败: {str(e)}")
        return
    
    print(f"测试引脚: GPIO {pin}")
    print("=" * 50)
    
    print("\n测试步骤:")
    print("1. 观察传感器干燥状态下的原始GPIO值")
    print("2. 用少量水滴到传感器上，观察GPIO值变化")
    print("3. 记录干燥和湿润状态下的GPIO值")
    print("\n按Enter键开始测试...")
    input()
    
    print("\n", "=" * 50)
    print("时间      原始GPIO值  状态")
    print("=" * 50)
    
    # 记录各状态的GPIO值
    dry_values = []
    wet_values = []
    
    try:
        # 首先记录干燥状态（前10秒）
        print("[提示] 第一阶段：记录干燥状态下的GPIO值")
        for i in range(10):
            timestamp = datetime.now().strftime('%H:%M:%S')
            gpio_value = GPIO.input(pin)
            dry_values.append(gpio_value)
            
            # 根据GPIO值显示状态
            status = "🔴 干燥" if gpio_value == 1 else "🟢 湿润"
            print(f"{timestamp}    {gpio_value}         {status}")
            
            time.sleep(1)
        
        print("\n[提示] 第二阶段：请在传感器上滴水")
        print("按Enter键继续...")
        input()
        print("=" * 50)
        
        # 记录湿润状态（接下来10秒）
        print("[提示] 记录湿润状态下的GPIO值")
        for i in range(10):
            timestamp = datetime.now().strftime('%H:%M:%S')
            gpio_value = GPIO.input(pin)
            wet_values.append(gpio_value)
            
            # 根据GPIO值显示状态
            status = "🔴 干燥" if gpio_value == 1 else "🟢 湿润"
            print(f"{timestamp}    {gpio_value}         {status}")
            
            time.sleep(1)
        
        print("\n" + "=" * 50)
        print("📋 测试结果分析")
        
        # 分析结果
        dry_avg = sum(dry_values) / len(dry_values)
        wet_avg = sum(wet_values) / len(wet_values)
        
        print(f"\n干燥状态GPIO值统计:")
        print(f"- 平均值: {dry_avg:.2f}")
        print(f"- 主要值: {'1（高电平）' if dry_avg > 0.5 else '0（低电平）'}")
        print(f"- 所有读数: {dry_values}")
        
        print(f"\n湿润状态GPIO值统计:")
        print(f"- 平均值: {wet_avg:.2f}")
        print(f"- 主要值: {'1（高电平）' if wet_avg > 0.5 else '0（低电平）'}")
        print(f"- 所有读数: {wet_values}")
        
        print("\n结论:")
        if dry_avg > wet_avg:
            print("✅ 传感器工作正常：干燥时输出高电平，湿润时输出低电平")
            print("建议：在rain_sensor.py中使用反转映射逻辑")
        elif dry_avg < wet_avg:
            print("✅ 传感器工作正常：干燥时输出低电平，湿润时输出高电平")
            print("建议：在rain_sensor.py中使用正向映射逻辑")
        else:
            print("❌ 传感器值没有明显变化，可能存在以下问题：")
            print("1. 传感器连接不正确")
            print("2. 传感器需要调整电位器")
            print("3. 水滴不够多或传感器不够敏感")
            print("4. 传感器本身可能有故障")
            
        print("\n根据测试结果，您可能需要修改rain_sensor.py中的映射逻辑")
        
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
    finally:
        try:
            GPIO.cleanup(pin)
            print("\nGPIO资源已清理")
        except:
            pass

def main():
    test_raw_gpio_rain()

if __name__ == "__main__":
    main()