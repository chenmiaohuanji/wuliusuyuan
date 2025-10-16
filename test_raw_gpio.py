#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的GPIO直接读取测试脚本
用于验证光敏电阻传感器的原始GPIO状态
"""

import time
import platform

def test_raw_gpio():
    """直接测试GPIO输入值，不做任何映射"""
    print("\n=== GPIO原始值直接测试 ===")
    print(f"运行环境: {platform.system()}")
    print("用途: 直接读取GPIO18的原始值，不做任何映射或转换")
    print("=" * 50)
    
    # 尝试导入GPIO库
    GPIO = None
    try:
        if platform.system() == 'Linux':
            import RPi.GPIO as GPIO
            print("✅ 成功导入RPi.GPIO")
        else:
            import gpio_mock as GPIO
            print("⚠️ 使用模拟GPIO库")
    except ImportError as e:
        print(f"❌ 导入GPIO库失败: {str(e)}")
        return
    
    # 配置GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(18, GPIO.IN)  # 先不设置上下拉电阻，使用默认模式
    
    print("GPIO18已配置为输入模式（默认设置）")
    print("\n请按以下步骤测试:")
    print("1. 查看正常光线下的GPIO值")
    print("2. 遮盖传感器，查看GPIO值变化")
    print("3. 按Ctrl+C退出测试")
    print("\n" + "=" * 50)
    print("时间      GPIO值  状态  变化")
    print("=" * 50)
    
    try:
        last_value = None
        
        while True:
            # 直接读取GPIO值
            raw_value = GPIO.input(18)
            
            # 获取时间
            timestamp = time.strftime('%H:%M:%S')
            
            # 状态判断（简单显示，不做复杂映射）
            state = "高电平(1)" if raw_value == 1 else "低电平(0)"
            
            # 变化标记
            change = "🔄 变化!" if raw_value != last_value and last_value is not None else "      "
            last_value = raw_value
            
            # 打印结果
            print(f"{timestamp}  {raw_value}      {state}  {change}")
            
            # 短暂延时
            time.sleep(0.5)
            
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
    finally:
        try:
            GPIO.cleanup()
            print("\nGPIO资源已清理")
        except:
            pass
    
    print("\n" + "=" * 50)
    print("测试说明:")
    print("- 这是原始GPIO值，未经过任何处理")
    print("- 请观察在不同光照条件下值的变化")
    print("- 如果值不变，可能需要检查传感器连接或调整传感器的电位器")
    print("- 4针光敏电阻模块通常有AO(模拟)和DO(数字)输出，请确认使用的是正确的引脚")

def main():
    test_raw_gpio()

if __name__ == "__main__":
    main()