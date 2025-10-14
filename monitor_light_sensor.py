#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
光敏电阻传感器实时监控脚本
用于即时观察传感器对光照变化的响应
"""

import time
import platform
from datetime import datetime

def realtime_monitor():
    """实时监控光敏电阻传感器状态"""
    print("\n=== 光敏电阻传感器实时监控 ===")
    print(f"运行环境: {platform.system()}")
    print("用途: 实时观察传感器对光照变化的响应")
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
    print(f"阈值设置: 黑暗<{sensor.threshold_dark}, 昏暗<{sensor.threshold_dim}, 明亮≥{sensor.threshold_bright}")
    print("GPIO配置: 使用上拉电阻")
    print("读取逻辑: 高电平=明亮，低电平=黑暗")
    print("=" * 50)
    print("\n实时监控开始!")
    print("提示:")
    print("- 正常光线下应显示'明亮'或'正常'")
    print("- 遮盖传感器应显示'黑暗'或'昏暗'")
    print("- 按Ctrl+C退出监控")
    print("- 每0.5秒更新一次")
    print("\n", "=" * 50)
    print("时间                原始值  GPIO值  光线等级      状态")
    print("=" * 50)
    
    try:
        # 记录最后状态，只在变化时显示特殊标记
        last_level = None
        
        while True:
            data = sensor.read()
            timestamp = datetime.now().strftime('%H:%M:%S.%f')[:-3]
            raw_value = data['raw_value']
            light_level = data['light_level']
            
            # 状态变化标记
            change_mark = "🔄 变化!" if light_level != last_level else "      "
            last_level = light_level
            
            # 根据光线等级显示不同颜色
            status_color = "✅" if light_level in ["明亮", "正常"] else "❌"
            status_msg = f"{status_color} {light_level}"
            
            # 显示原始GPIO值（如果有）
            raw_gpio_info = f"  GPIO:{data.get('raw_gpio', '-')}" if 'raw_gpio' in data else ""
            
            print(f"{timestamp}    {raw_value:5d}  {raw_gpio_info}  {light_level:4s}    {change_mark}")
            time.sleep(0.5)  # 0.5秒更新一次
            
    except KeyboardInterrupt:
        print("\n\n用户中断监控")
    finally:
        try:
            sensor.cleanup()
            print("\n传感器资源已清理")
        except:
            pass

def main():
    realtime_monitor()

if __name__ == "__main__":
    main()