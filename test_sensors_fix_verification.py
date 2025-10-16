#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证大面积雨滴模块和光敏电阻传感器修复后的功能测试脚本
"""

import time
import platform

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

def test_light_sensor():
    """测试光敏电阻传感器功能"""
    print("\n=== 测试光敏电阻传感器 ===")
    try:
        from light_sensor import LightSensor
        light_sensor = LightSensor(pin=18, has_hardware=HAS_HARDWARE)
        print(f"光敏电阻传感器已初始化 (GPIO{18}, {'硬件模式' if HAS_HARDWARE else '模拟模式'})")
        
        # 读取传感器数据
        light_data = light_sensor.read()
        print(f"光敏电阻传感器 - 原始值: {light_data['raw_value']}")
        print(f"光敏电阻传感器 - 光线等级: {light_data['light_level']}")
        return True
    except Exception as e:
        print(f"测试光敏电阻传感器失败: {str(e)}")
        return False

def test_rain_sensor():
    """测试雨滴传感器功能"""
    print("\n=== 测试雨滴传感器 ===")
    try:
        from rain_sensor import RainSensor
        rain_sensor = RainSensor(pin=25, has_hardware=HAS_HARDWARE)
        print(f"雨滴传感器已初始化 (GPIO{25}, {'硬件模式' if HAS_HARDWARE else '模拟模式'})")
        
        # 读取传感器数据
        rain_data = rain_sensor.read()
        print(f"雨滴传感器 - 原始值: {rain_data['raw_value']}")
        print(f"雨滴传感器 - 是否有雨: {'是' if rain_data['has_rain'] else '否'}")
        print(f"雨滴传感器 - 雨量等级: {rain_data['rain_level']}")
        return True
    except Exception as e:
        print(f"测试雨滴传感器失败: {str(e)}")
        return False

def main():
    """主函数"""
    print("大面积雨滴模块和光敏电阻传感器功能验证测试")
    print(f"运行环境: {platform.system()}")
    print(f"运行模式: {'硬件模式' if HAS_HARDWARE else '模拟模式'}")
    print("=" * 50)
    
    # 初始化GPIO
    GPIO.setmode(GPIO.BCM)
    
    try:
        # 测试两个传感器
        light_success = test_light_sensor()
        rain_success = test_rain_sensor()
        
        # 总结测试结果
        print("\n" + "=" * 50)
        print("测试结果总结:")
        print(f"光敏电阻传感器测试: {'成功' if light_success else '失败'}")
        print(f"雨滴传感器测试: {'成功' if rain_success else '失败'}")
        
        if light_success and rain_success:
            print("\n🎉 所有传感器测试通过！")
            print("✅ 已修复光敏电阻传感器'status'键错误问题")
        else:
            print("\n❌ 部分传感器测试失败，请检查相关代码")
            
    except KeyboardInterrupt:
        print("\n用户中断测试")
    finally:
        # 清理GPIO资源
        try:
            GPIO.cleanup()
            print("GPIO资源已清理")
        except:
            pass

if __name__ == "__main__":
    main()