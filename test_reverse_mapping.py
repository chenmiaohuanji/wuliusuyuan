#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
光敏电阻传感器反转映射测试脚本
用于测试GPIO值与光线状态的反向映射关系
"""

import time
import platform
from datetime import datetime

def test_reverse_mapping():
    """测试光敏电阻传感器的反向映射逻辑"""
    print("\n=== 光敏电阻传感器反转映射测试 ===")
    print(f"运行环境: {platform.system()}")
    print("当前逻辑: GPIO=1 -> 黑暗, GPIO=0 -> 明亮")
    print("=" * 50)
    
    # 导入传感器模块
    try:
        from light_sensor import LightSensor
        print("✅ 成功导入LightSensor类")
    except ImportError as e:
        print(f"❌ 导入LightSensor失败: {str(e)}")
        return
    
    # 创建传感器实例
    has_hardware = platform.system() == 'Linux'
    sensor = LightSensor(
        pin=18, 
        has_hardware=has_hardware,
        threshold_dark=300,
        threshold_dim=500,
        threshold_bright=700
    )
    
    print(f"传感器配置: 硬件模式={'✅' if sensor.has_hardware else '❌'}")
    print(f"GPIO引脚: {sensor.pin}")
    print(f"GPIO模式: 默认输入模式")
    print("映射逻辑: 高电平(1) -> 黑暗, 低电平(0) -> 明亮")
    print("=" * 50)
    
    print("\n测试步骤:")
    print("1. 观察正常光线下的读数")
    print("2. 遮盖传感器，观察读数变化")
    print("3. 恢复正常光线，观察读数变化")
    print("\n按Enter键开始测试...")
    input()
    
    print("\n", "=" * 50)
    print("时间      原始GPIO  映射值  光线等级")
    print("=" * 50)
    
    try:
        for i in range(20):  # 测试20次，每次1秒
            data = sensor.read()
            timestamp = datetime.now().strftime('%H:%M:%S')
            raw_value = data['raw_value']
            light_level = data['light_level']
            raw_gpio = data.get('raw_gpio', '-')
            
            # 根据GPIO值显示不同的状态标记
            if raw_gpio == 1:
                gpio_status = "🔴 GPIO=1 (黑暗)"
            elif raw_gpio == 0:
                gpio_status = "🟢 GPIO=0 (明亮)"
            else:
                gpio_status = f"⚪ GPIO={raw_gpio}"
            
            print(f"{timestamp}    {raw_gpio}       {raw_value:4d}   {light_level:4s}")
            
            # 每5次提示一次
            if (i+1) % 5 == 0:
                if i+1 <= 10:
                    print(f"\n[提示] 第{(i+1)//5}阶段 - {'遮盖传感器' if (i+1) == 5 else '保持遮盖'}")
                else:
                    print(f"\n[提示] 第{(i+1)//5}阶段 - {'恢复正常光线' if (i+1) == 15 else '保持正常光线'}")
                print("=" * 50)
            
            time.sleep(1)
        
        print("\n" + "=" * 50)
        print("📋 测试完成")
        print("\n结论:")
        print("- 如果遮盖时GPIO值变为1，则反向映射正常")
        print("- 如果遮盖时GPIO值仍为0，请检查传感器连接")
        print("- 如果GPIO值始终不变，可能需要调整传感器上的电位器")
        print("\n注意事项:")
        print("1. 4针光敏电阻模块通常有AO(模拟)和DO(数字)输出")
        print("2. 请确认您连接的是DO数字输出引脚")
        print("3. 如果传感器有可调电位器，请尝试调整它来改变灵敏度")
        
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
    finally:
        try:
            sensor.cleanup()
            print("\n传感器资源已清理")
        except:
            pass

def main():
    test_reverse_mapping()

if __name__ == "__main__":
    main()