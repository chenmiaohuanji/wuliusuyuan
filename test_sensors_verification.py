#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
传感器修复验证脚本
同时测试雨滴传感器和光敏传感器的功能
"""

import time
import platform
from datetime import datetime

def verify_sensors():
    """验证传感器功能"""
    print("\n=== 传感器修复验证 ===")
    print(f"运行环境: {platform.system()}")
    print("更新频率: 1秒/次")
    print("按 Ctrl+C 停止测试")
    print("=" * 70)
    
    # 导入传感器模块
    sensors = {}
    try:
        # 导入雨滴传感器
        from rain_sensor import RainSensor
        print("✅ 成功导入RainSensor类")
        sensors['rain'] = True
        
        # 导入光敏传感器
        from light_sensor import LightSensor
        print("✅ 成功导入LightSensor类")
        sensors['light'] = True
    except ImportError as e:
        print(f"❌ 导入模块失败: {str(e)}")
        return
    
    # 创建设置
    has_hardware = platform.system() == 'Linux'
    print(f"硬件模式: {'✅ 启用' if has_hardware else '❌ 禁用（模拟模式）'}")
    
    # 创建传感器实例
    try:
        # 雨滴传感器配置
        rain_sensor = None
        if sensors['rain']:
            rain_sensor = RainSensor(pin=17, has_hardware=has_hardware)
            rain_sensor.set_threshold(200)  # 降低阈值以提高灵敏度
            print(f"\n雨滴传感器配置:")
            print(f"- 引脚: GPIO 17")
            print(f"- 阈值: {rain_sensor.get_threshold()}")
            print(f"- 映射逻辑: GPIO=1 -> 有雨, GPIO=0 -> 干燥")
        
        # 光敏传感器配置
        light_sensor = None
        if sensors['light']:
            light_sensor = LightSensor(pin=18, has_hardware=has_hardware)
            print(f"\n光敏传感器配置:")
            print(f"- 引脚: GPIO 18")
            print(f"- 映射逻辑: GPIO=1 -> 黑暗, GPIO=0 -> 明亮")
    except Exception as e:
        print(f"❌ 创建传感器实例失败: {str(e)}")
        return
    
    print("\n" + "=" * 70)
    print("时间      传感器    GPIO值  映射值  状态      等级")
    print("=" * 70)
    
    # 测试阶段控制
    stage = 1
    stage_time = time.time()
    
    try:
        while True:
            current_time = time.time()
            
            # 每10秒切换测试阶段
            if current_time - stage_time > 10:
                stage += 1
                stage_time = current_time
                if stage > 4:
                    stage = 1
            
            # 显示当前测试阶段
            if int(current_time - stage_time) == 0:
                if stage == 1:
                    print("[阶段1] 两个传感器都保持正常状态（不遮盖、不滴水）")
                elif stage == 2:
                    print("[阶段2] 遮盖光敏传感器，保持雨滴传感器干燥")
                elif stage == 3:
                    print("[阶段3] 恢复光敏传感器，向雨滴传感器滴水")
                elif stage == 4:
                    print("[阶段4] 两个传感器都恢复正常状态")
                print("=" * 70)
            
            # 读取和显示雨滴传感器数据
            if sensors['rain'] and rain_sensor:
                rain_data = rain_sensor.read()
                timestamp = datetime.now().strftime('%H:%M:%S')
                rain_raw_gpio = rain_data.get('raw_gpio', 'N/A')
                rain_raw_value = rain_data['raw_value']
                rain_has = rain_data['has_rain']
                rain_level = rain_data['rain_level']
                
                print(f"{timestamp}    雨滴      {rain_raw_gpio}       {rain_raw_value:4d}   {'有雨' if rain_has else '干燥'}    {rain_level:4s}")
            
            # 读取和显示光敏传感器数据
            if sensors['light'] and light_sensor:
                light_data = light_sensor.read()
                timestamp = datetime.now().strftime('%H:%M:%S')
                light_raw_gpio = light_data.get('raw_gpio', 'N/A')
                light_raw_value = light_data['raw_value']
                light_level = light_data['light_level']
                light_status = "黑暗" if light_level == "dark" else "明亮" if light_level == "bright" else "中等"
                
                print(f"{timestamp}    光敏      {light_raw_gpio}       {light_raw_value:4d}   {light_status}      {light_level:4s}")
            
            # 等待1秒
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n🛑 测试已停止")
    finally:
        # 清理资源
        if sensors['rain'] and rain_sensor:
            try:
                rain_sensor.cleanup()
            except:
                pass
        if sensors['light'] and light_sensor:
            try:
                light_sensor.cleanup()
            except:
                pass
    
    print("\n" + "=" * 70)
    print("📋 测试总结")
    print("\n如果传感器行为异常，请根据以下建议进行排查:")
    print("1. 检查硬件连接是否正确")
    print("2. 调整传感器上的电位器（如果有）")
    print("3. 根据实际GPIO值修改相应的映射逻辑")
    print("4. 调整检测阈值以适应您的环境")

def main():
    verify_sensors()

if __name__ == "__main__":
    main()