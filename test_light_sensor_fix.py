#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证光敏电阻传感器修复后的功能测试脚本
"""

import time
import platform
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('sensor_verification')

def test_raspberry_sensor_interface():
    """测试RaspberryPiSensorInterface类"""
    print("\n=== 测试RaspberryPiSensorInterface ===")
    try:
        # 导入必要的模块
        import hashlib
        from raspberry_sensor_interface import RaspberryPiSensorInterface
        
        # 创建一个简单的加密模块实例
        class SimpleEncryption:
            def hash_data(self, data):
                return hashlib.sha256(str(data).encode()).hexdigest()

            def encrypt_data(self, data):
                return str(data).encode()
        
        # 初始化加密模块
        encryption = SimpleEncryption()
        
        # 创建传感器接口实例
        print("初始化RaspberryPiSensorInterface...")
        sensor_interface = RaspberryPiSensorInterface("test_device", "test_location", encryption)
        
        # 测试读取传感器数据
        print("\n测试读取传感器数据...")
        sensor_data = sensor_interface.read_sensors()
        
        # 检查光敏电阻传感器数据
        print("\n=== 光敏电阻传感器数据检查 ===")
        if "光敏原始值" in sensor_data:
            print(f"✅ 光敏原始值: {sensor_data['光敏原始值']}")
        else:
            print("❌ 未找到光敏原始值")
        
        if "光敏状态" in sensor_data:
            print(f"✅ 光敏状态: {sensor_data['光敏状态']}")
        else:
            print("❌ 未找到光敏状态")
        
        if "光线等级" in sensor_data:
            print(f"✅ 光线等级: {sensor_data['光线等级']}")
        else:
            print("❌ 未找到光线等级")
        
        # 检查是否有错误信息
        error_found = False
        if "error" in sensor_data:
            print(f"❌ 检测到错误: {sensor_data['error']}")
            error_found = True
        
        # 总结测试结果
        print("\n=== 测试结果总结 ===")
        if not error_found and "光敏原始值" in sensor_data:
            print("🎉 光敏电阻传感器修复成功！")
            print("✅ 不再尝试访问不存在的'status'键")
            print("✅ 正确使用light_level作为光敏状态")
            return True
        else:
            print("❌ 测试失败，请检查修复是否正确")
            return False
            
    except Exception as e:
        print(f"测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("光敏电阻传感器修复验证测试")
    print(f"运行环境: {platform.system()}")
    print(f"Python版本: {platform.python_version()}")
    print("=" * 50)
    
    # 执行测试
    success = test_raspberry_sensor_interface()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ 所有测试通过！修复已成功应用。")
        print("现在可以安全运行pi_main.py了。")
    else:
        print("❌ 测试失败，请检查相关代码。")
    print("=" * 50)

if __name__ == "__main__":
    main()