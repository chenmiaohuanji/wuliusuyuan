#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
光敏电阻传感器快速测试脚本
专注于测试反转映射后的遮盖检测
"""

import time
import platform
from datetime import datetime

def quick_test_light_sensor():
    """快速测试光敏电阻传感器的遮盖检测"""
    print("\n=== 光敏电阻传感器遮盖检测快速测试 ===")
    print(f"运行环境: {platform.system()}")
    print("专注测试: 修复后是否能正确检测光照状态")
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
    print(f"阈值设置: 黑暗={sensor.threshold_dark}, 昏暗={sensor.threshold_dim}, 明亮={sensor.threshold_bright}")
    print("GPIO配置: 使用上拉电阻")
    print("读取逻辑: 高电平=明亮，低电平=黑暗")
    print("=" * 50)
    
    print("\n测试流程:")
    print("1. 正常光线测试 (5秒)")
    print("2. 遮盖测试 (10秒)")
    print("3. 恢复测试 (5秒)")
    print("\n请准备好遮盖物，按Enter键开始测试...")
    input()
    
    try:
        # 1. 正常光线测试
        print("\n📊 正常光线测试:")
        print("请确保传感器暴露在正常光线下")
        normal_readings = []
        for i in range(5):
            data = sensor.read()
            timestamp = datetime.now().strftime('%H:%M:%S')
            print(f"[{timestamp}] 原始值: {data['raw_value']}, 光线等级: {data['light_level']}")
            normal_readings.append(data)
            time.sleep(1)
        
        # 2. 遮盖测试
        print("\n📊 遮盖测试 (关键测试):")
        print("请立即用手或物体完全遮盖传感器!")
        # 给用户3秒准备时间
        for i in range(3, 0, -1):
            print(f"开始遮盖倒计时: {i}...", end="\r")
            time.sleep(1)
        print("开始记录遮盖状态!         ")
        
        covered_readings = []
        dark_detected = False
        for i in range(10):  # 测试10秒
            data = sensor.read()
            timestamp = datetime.now().strftime('%H:%M:%S')
            
            # 记录是否检测到黑暗
            if data['light_level'] == "黑暗":
                dark_detected = True
                status = "✅ 检测到黑暗!"
            else:
                status = f"当前状态: {data['light_level']}"
            
            print(f"[{timestamp}] 原始值: {data['raw_value']}, {status}")
            covered_readings.append(data)
            time.sleep(1)
        
        # 3. 恢复测试
        print("\n📊 恢复测试:")
        print("请移开遮盖，恢复正常光线")
        recovery_readings = []
        for i in range(5):
            data = sensor.read()
            timestamp = datetime.now().strftime('%H:%M:%S')
            print(f"[{timestamp}] 原始值: {data['raw_value']}, 光线等级: {data['light_level']}")
            recovery_readings.append(data)
            time.sleep(1)
        
        # 总结结果
        print("\n" + "=" * 50)
        print("📋 测试总结")
        
        if dark_detected:
            print("✅ 测试成功! 成功检测到黑暗环境")
            # 找出黑暗时的最小原始值
            min_covered = min([r['raw_value'] for r in covered_readings])
            print(f"遮盖时最小原始值: {min_covered}")
            print(f"当前黑暗阈值: {sensor.threshold_dark}")
        else:
            print("❌ 测试失败: 未能检测到黑暗环境")
            # 分析遮盖时的数据
            if covered_readings:
                avg_covered = sum([r['raw_value'] for r in covered_readings]) / len(covered_readings)
                print(f"遮盖时平均原始值: {avg_covered}")
                print(f"当前黑暗阈值: {sensor.threshold_dark}")
                print("\n建议:")
                print("1. 检查传感器接线是否正确")
                print("2. 尝试更厚的遮盖物")
                print("3. 调整light_sensor.py中的阈值或映射逻辑")
        
        print("\n" + "=" * 50)
        print("提示: 4针光敏电阻模块通常有AO(模拟)和DO(数字)输出")
        print("请确认您使用的是正确的输出引脚")
        print("如果持续有问题，请尝试切换到模拟读数模式")
        
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
    finally:
        try:
            sensor.cleanup()
            print("\n传感器资源已清理")
        except:
            pass

def main():
    quick_test_light_sensor()

if __name__ == "__main__":
    main()