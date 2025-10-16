#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DHT22温湿度传感器测试脚本
用于验证重试机制和错误处理
"""

import time
import platform
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('dht22_test')

def test_dht22_sensor():
    """测试DHT22传感器读取，包含重试机制"""
    print("\n=== DHT22温湿度传感器测试 ===")
    print(f"运行环境: {platform.system()}")
    print(f"Python版本: {platform.python_version()}")
    print("=" * 50)
    
    # 检测是否有硬件支持
    has_hardware = False
    dht_sensor = None
    gpio_mock = None
    
    # 根据平台导入相应模块
    if platform.system() == 'Linux':
        try:
            import board
            import adafruit_dht
            print("✅ 成功导入硬件库")
            has_hardware = True
        except ImportError as e:
            print(f"❌ 硬件库导入失败: {str(e)}")
            try:
                import gpio_mock
                print("⚠️  使用模拟模块")
            except ImportError:
                print("❌ 模拟模块也无法导入")
    else:
        try:
            import gpio_mock
            print("⚠️  Windows环境，使用模拟模块")
        except ImportError:
            print("❌ 模拟模块无法导入")
    
    # 初始化传感器
    if has_hardware:
        try:
            print("初始化DHT22传感器...")
            dht_sensor = adafruit_dht.DHT22(board.D4)
            print("✅ DHT22传感器初始化成功")
        except Exception as e:
            print(f"❌ DHT22传感器初始化失败: {str(e)}")
            has_hardware = False
    
    # 测试读取函数，包含重试逻辑
    def read_dht_with_retry(sensor, max_retries=3):
        """带重试机制的DHT22读取函数"""
        retry_count = 0
        temperature = None
        humidity = None
        
        while retry_count < max_retries and (temperature is None or humidity is None):
            try:
                print(f"🔄 读取尝试 {retry_count + 1}/{max_retries}")
                temperature = sensor.temperature
                humidity = sensor.humidity
                
                if temperature is not None and humidity is not None:
                    print(f"✅ 读取成功: 温度={temperature:.2f}°C, 湿度={humidity:.2f}%")
                else:
                    print(f"❓ 读取结果为None: 温度={temperature}, 湿度={humidity}")
                    time.sleep(0.5)  # 短暂延时后重试
            except Exception as e:
                print(f"❌ 读取错误: {str(e)}")
                time.sleep(0.5)  # 短暂延时后重试
            
            retry_count += 1
            
        return temperature, humidity
    
    # 运行测试
    try:
        print("\n开始测试读取...")
        print("=" * 50)
        
        # 测试1: 带重试机制的硬件读取
        if has_hardware and dht_sensor:
            print("\n📊 测试1: 硬件读取测试")
            temp, hum = read_dht_with_retry(dht_sensor)
            
            if temp is not None and hum is not None:
                print(f"🎉 硬件读取最终成功: 温度={temp:.2f}°C, 湿度={hum:.2f}%")
            else:
                print("❌ 硬件读取多次尝试后仍失败")
                # 尝试使用模拟数据作为备选
                if hasattr(gpio_mock, 'simulate_dht22_read'):
                    print("\n🔄 切换到模拟数据模式")
                    dht_data = gpio_mock.simulate_dht22_read(4)
                    print(f"✅ 模拟数据: 温度={dht_data['temperature']}°C, 湿度={dht_data['humidity']}%")
        else:
            print("\n⚠️  硬件模式不可用，跳过硬件测试")
        
        # 测试2: 模拟数据回退机制
        print("\n📊 测试2: 模拟数据回退机制")
        if hasattr(gpio_mock, 'simulate_dht22_read'):
            dht_data = gpio_mock.simulate_dht22_read(4)
            print(f"✅ 模拟数据回退成功: 温度={dht_data['temperature']}°C, 湿度={dht_data['humidity']}%")
        else:
            print("❌ 模拟数据回退失败: 模拟模块不可用")
        
        # 测试3: 短时间内多次读取（验证稳定性）
        print("\n📊 测试3: 稳定性测试（连续读取3次）")
        for i in range(3):
            print(f"\n--- 读取 #{i+1} ---")
            if has_hardware and dht_sensor:
                try:
                    temp = dht_sensor.temperature
                    hum = dht_sensor.humidity
                    if temp is not None and hum is not None:
                        print(f"✅ 读取成功: 温度={temp:.2f}°C, 湿度={hum:.2f}%")
                    else:
                        print("❓ 读取结果为None")
                except Exception as e:
                    print(f"❌ 读取错误: {str(e)}")
            else:
                if hasattr(gpio_mock, 'simulate_dht22_read'):
                    dht_data = gpio_mock.simulate_dht22_read(4)
                    print(f"⚠️  模拟数据: 温度={dht_data['temperature']}°C, 湿度={dht_data['humidity']}%")
            time.sleep(2)  # DHT传感器需要至少2秒间隔
        
        # 总结测试结果
        print("\n" + "=" * 50)
        print("📋 测试结果总结")
        print(f"硬件支持: {'✅ 可用' if has_hardware else '❌ 不可用'}")
        print(f"模拟模块: {'✅ 可用' if hasattr(gpio_mock, 'simulate_dht22_read') else '❌ 不可用'}")
        print(f"重试机制: ✅ 已实现")
        print(f"错误处理: ✅ 已增强")
        print(f"数据回退: {'✅ 已实现' if hasattr(gpio_mock, 'simulate_dht22_read') else '⚠️  部分实现'}")
        print("=" * 50)
        print("\n💡 提示：如果在树莓派上运行时仍遇到'A full buffer was not returned'错误：")
        print("   1. 检查传感器连接是否正确（VCC接3.3V，GND接地，DATA接GPIO4）")
        print("   2. 确保数据线有上拉电阻（10KΩ到3.3V）")
        print("   3. 避免使用过长的连接线")
        print("   4. 确保传感器供电稳定")
        print("   5. 当前代码已实现重试机制和模拟数据回退，系统仍可继续工作")
        
    except KeyboardInterrupt:
        print("\n用户中断测试")
    except Exception as e:
        print(f"\n测试过程中出现未预期的错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n测试结束")

def main():
    """主函数"""
    print("=" * 50)
    print("DHT22温湿度传感器修复验证测试")
    print("此脚本测试重试机制和错误处理改进")
    print("=" * 50)
    
    test_dht22_sensor()

if __name__ == "__main__":
    main()