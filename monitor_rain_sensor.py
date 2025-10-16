#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
雨滴传感器实时监控脚本
用于持续监控雨滴传感器状态并实时显示变化
"""

import time
import platform
from datetime import datetime

def monitor_rain_sensor():
    """实时监控雨滴传感器状态"""
    print("\n=== 雨滴传感器实时监控 ===")
    print(f"运行环境: {platform.system()}")
    print("当前逻辑: GPIO=1 -> 干燥, GPIO=0 -> 有雨")
    print("更新频率: 0.5秒/次")
    print("按 Ctrl+C 停止监控")
    print("=" * 50)
    
    # 导入传感器模块
    try:
        from rain_sensor import RainSensor
        print("✅ 成功导入RainSensor类")
    except ImportError as e:
        print(f"❌ 导入RainSensor失败: {str(e)}")
        return
    
    # 设置GPIO引脚和阈值
    pin = 17  # 默认使用GPIO17，可根据实际连接修改
    threshold = 200  # 设置较低的阈值以提高灵敏度
    has_hardware = platform.system() == 'Linux'
    
    # 创建传感器实例
    sensor = RainSensor(pin=pin, has_hardware=has_hardware)
    sensor.set_threshold(threshold)
    
    print(f"传感器配置: 硬件模式={'✅' if sensor.has_hardware else '❌'}")
    print(f"GPIO引脚: {sensor.pin}")
    print(f"当前阈值: {sensor.get_threshold()}")
    print("映射逻辑: 高电平(1) -> 干燥, 低电平(0) -> 有雨")
    print("=" * 50)
    
    # 获取GPIO模块以便读取原始值
    try:
        if sensor.has_hardware:
            if platform.system() == 'Linux':
                import RPi.GPIO as GPIO
            else:
                import gpio_mock as GPIO
            GPIO.setmode(GPIO.BCM)
    except:
        pass
    
    # 保存上一次的状态，用于检测变化
    last_has_rain = None
    
    print("\n开始监控...")
    print("时间                原始值  GPIO值  有雨  雨量等级      状态变化")
    print("=" * 60)
    
    try:
        while True:
            # 读取传感器数据
            data = sensor.read()
            timestamp = datetime.now().strftime('%H:%M:%S.%f')[:-3]
            raw_value = data['raw_value']
            has_rain = data['has_rain']
            rain_level = data['rain_level']
            raw_gpio = data.get('raw_gpio', 'N/A')  # 从data中获取原始GPIO值
            
            # 检测状态变化
            status_change = ""
            if last_has_rain is not None:
                if has_rain and not last_has_rain:
                    status_change = "🌧️ 开始下雨"
                elif not has_rain and last_has_rain:
                    status_change = "☀️ 雨停了"
            last_has_rain = has_rain
            
            # 根据是否有雨使用不同的显示格式
            if has_rain:
                rain_status = "🔴 有雨"
            else:
                rain_status = "🟢 干燥"
            
            # 打印数据行
            print(f"{timestamp}    {raw_value:4d}    {raw_gpio}     {'✅' if has_rain else '❌'}    {rain_level:6s}    {status_change}")
            
            # 短暂等待后继续
            time.sleep(0.5)
            
    except KeyboardInterrupt:
        print("\n\n🛑 监控已停止")
    finally:
        try:
            sensor.cleanup()
            print("\n传感器资源已清理")
        except:
            pass

    print("\n" + "=" * 50)
    print("📋 监控总结")
    print("\n问题排查建议:")
    print("1. 如果始终显示'干燥'，请检查:")
    print("   - 传感器是否正确连接到GPIO")
    print("   - 传感器上的可调电位器是否需要调整")
    print("   - 是否使用了足够的水分测试传感器")
    print("2. 如果连接不稳定，可以尝试:")
    print("   - 降低检测阈值（目前设置为200）")
    print("   - 检查接线是否牢固")
    print("   - 确保传感器没有被灰尘或污垢覆盖")

def main():
    monitor_rain_sensor()

if __name__ == "__main__":
    main()