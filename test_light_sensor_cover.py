#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
光敏电阻传感器修复验证脚本
验证遮盖时能正确显示'黑暗'状态
"""

import time
import platform
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('light_sensor_fix_test')

def test_light_sensor_response():
    """测试光敏电阻传感器对光线变化的响应"""
    print("\n=== 光敏电阻传感器修复验证 ===")
    print(f"运行环境: {platform.system()}")
    print(f"Python版本: {platform.python_version()}")
    print("测试目标: 验证遮盖时显示'黑暗'状态")
    print("=" * 50)
    
    # 导入传感器模块
    try:
        from light_sensor import LightSensor
        print("✅ 成功导入LightSensor类")
    except ImportError as e:
        print(f"❌ 导入LightSensor失败: {str(e)}")
        return False
    
    # 检测硬件支持情况
    is_linux = platform.system() == 'Linux'
    print(f"系统检测: {'Linux/树莓派' if is_linux else '非Linux环境'}")
    
    # 创建传感器实例
    print("\n初始化传感器...")
    has_hardware = is_linux  # 在Linux环境假定有硬件
    try:
        # 使用GPIO18，与主程序一致
        sensor = LightSensor(
            pin=18, 
            has_hardware=has_hardware,
            # 与light_sensor.py中一致的阈值设置
            threshold_dark=150,
            threshold_dim=400,
            threshold_bright=700
        )
        print(f"✅ 传感器初始化成功")
        print(f"硬件模式: {'启用' if sensor.has_hardware else '禁用'}")
    except Exception as e:
        print(f"❌ 传感器初始化失败: {str(e)}")
        return False
    
    # 测试函数
    def read_and_display(count):
        """读取并显示传感器数据"""
        try:
            data = sensor.read()
            timestamp_str = datetime.now().strftime('%H:%M:%S')
            print(f"[{timestamp_str}] 读取 #{count}")
            print(f"  原始值: {data['raw_value']}")
            print(f"  光线等级: {data['light_level']}")
            
            # 验证遮盖状态
            if data['raw_value'] < sensor.threshold_dark:
                print("  ✓ 状态正确: 检测到黑暗环境")
            elif data['light_level'] == "明亮":
                print("  🔆 当前为明亮环境")
            else:
                print(f"  ℹ️ 当前为{data['light_level']}环境")
            
            print("  ------------------------")
            return data
        except Exception as e:
            print(f"  ❌ 读取错误: {str(e)}")
            return None
    
    # 运行测试
    print("\n🔄 开始测试序列:")
    print("  1. 先读取初始环境光线")
    print("  2. 请用手或物体完全遮盖传感器")
    print("  3. 验证是否显示'黑暗'状态")
    print("  4. 移开遮盖，恢复正常光线")
    print("  5. 验证是否恢复'明亮'状态")
    print("\n" + "=" * 50)
    
    try:
        # 第1阶段：初始环境
        print("\n📊 阶段1: 初始环境测试")
        print("请确保传感器暴露在正常光线下")
        print("3秒后开始读取...")
        for i in range(3, 0, -1):
            print(f"  {i}...", end="\r")
            time.sleep(1)
        print("  开始!")
        
        # 连续读取3次初始环境
        initial_readings = []
        for i in range(1, 4):
            data = read_and_display(i)
            if data:
                initial_readings.append(data)
            time.sleep(1)
        
        # 第2阶段：遮盖测试
        print("\n📊 阶段2: 遮盖测试 (关键验证)")
        print("请立即用手或物体完全遮盖传感器!")
        print("5秒内开始读取...")
        for i in range(5, 0, -1):
            print(f"  请遮盖传感器: {i}...", end="\r")
            time.sleep(1)
        print("  开始读取遮盖状态!")
        
        # 连续读取5次遮盖状态
        covered_readings = []
        success = False
        for i in range(1, 6):
            data = read_and_display(i)
            if data:
                covered_readings.append(data)
                # 检查是否成功检测到黑暗
                if data['raw_value'] < sensor.threshold_dark and data['light_level'] == "黑暗":
                    success = True
            time.sleep(1)
        
        # 第3阶段：恢复测试
        print("\n📊 阶段3: 恢复测试")
        print("请移开遮盖，恢复正常光线")
        print("3秒后开始读取...")
        for i in range(3, 0, -1):
            print(f"  {i}...", end="\r")
            time.sleep(1)
        print("  开始!")
        
        # 连续读取3次恢复状态
        recovery_readings = []
        for i in range(1, 4):
            data = read_and_display(i)
            if data:
                recovery_readings.append(data)
            time.sleep(1)
        
        # 测试结果分析
        print("\n" + "=" * 50)
        print("📋 测试结果分析")
        print(f"硬件模式: {'✅ 启用' if sensor.has_hardware else '❌ 禁用 (模拟模式)'}")
        
        # 检查遮盖是否成功检测
        if success:
            print("✅ 修复成功: 成功检测到黑暗环境")
            print("   传感器能正确响应光线变化")
        else:
            print("❌ 修复未完全生效: 未能检测到黑暗环境")
            
            # 分析可能的原因
            if covered_readings:
                avg_raw = sum(r['raw_value'] for r in covered_readings) / len(covered_readings)
                print(f"   遮盖时平均原始值: {avg_raw}")
                print(f"   黑暗阈值: {sensor.threshold_dark}")
                
                if avg_raw >= sensor.threshold_dark:
                    print("   ⚠️  原因分析:")
                    print("   1. 可能遮盖不够完全，仍有光线进入")
                    print("   2. 传感器灵敏度可能需要调整")
                    print("   3. 请尝试使用更厚的遮盖物")
            
        # 提供调整建议
        print("\n💡 调整建议:")
        print("1. 如果遮盖时仍显示明亮，可尝试:")
        print("   - 增加遮盖物厚度，确保完全遮光")
        print("   - 调整light_sensor.py中的阈值参数")
        print("   - 检查传感器接线是否正确")
        print("2. 阈值调整参考:")
        print(f"   - 黑暗阈值: {sensor.threshold_dark}")
        print(f"   - 昏暗阈值: {sensor.threshold_dim}")
        print(f"   - 明亮阈值: {sensor.threshold_bright}")
        
        print("\n" + "=" * 50)
        print("测试完成。如果仍有问题，请检查传感器硬件或调整代码中的参数。")
        
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
    except Exception as e:
        print(f"\n测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # 清理资源
        try:
            sensor.cleanup()
            print("传感器资源已清理")
        except:
            pass
    
    return success

def main():
    """主函数"""
    print("=" * 50)
    print("光敏电阻传感器修复验证工具")
    print("此工具验证遮盖传感器时是否正确显示'黑暗'状态")
    print("=" * 50)
    
    test_light_sensor_response()

if __name__ == "__main__":
    main()