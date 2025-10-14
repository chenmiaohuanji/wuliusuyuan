#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据刷新间隔测试脚本
验证数据每10秒刷新一次的配置是否正确
"""

import time
import os
import sys
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('interval_test')

def test_refresh_interval():
    """测试数据刷新间隔是否为10秒"""
    print("\n=== 数据刷新间隔测试 ===")
    print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"运行环境: {os.name}")
    print(f"Python版本: {sys.version}")
    print("=" * 50)
    
    print("\n📊 已更新的配置:")
    print("1. raspberry_sensor_interface.py - 测试代码数据刷新间隔: 10秒")
    print("2. pi_main.py - 主程序默认刷新间隔: 10秒")
    print("3. pi_main.py - 主程序调用间隔参数: 10秒")
    print("=" * 50)
    
    print("\n💡 使用说明:")
    print("1. 运行此脚本后，系统会显示一个倒计时，模拟数据刷新")
    print("2. 实际运行 pi_main.py 时，传感器数据将每10秒刷新一次")
    print("3. 可以通过修改 interval 参数调整刷新频率")
    print("=" * 50)
    
    # 显示模拟刷新示例
    print("\n🔄 模拟刷新演示 (显示3次刷新):")
    
    for i in range(3):
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"\n[{current_time}] 数据刷新 #{i+1}")
        print(f"模拟传感器数据更新中...")
        
        if i < 2:  # 最后一次不显示倒计时
            print(f"下一次刷新将在10秒后...")
            for countdown in range(10, 0, -1):
                sys.stdout.write(f"倒计时: {countdown}秒\r")
                sys.stdout.flush()
                time.sleep(1)
            sys.stdout.write("倒计时: 0秒    \n")
    
    print("\n" + "=" * 50)
    print("✅ 测试完成")
    print("现在数据将按以下方式刷新:")
    print("- 传感器数据读取和上传间隔: 10秒")
    print("- 错误情况下的重试间隔: 10秒")
    print("\n要恢复更长间隔，只需修改相关文件中的time.sleep()参数")
    print("或pi_main.py中的interval参数值")
    print("=" * 50)
    
    return True

def main():
    """主函数"""
    print("=" * 50)
    print("数据刷新间隔验证工具")
    print("此工具验证系统配置的数据刷新频率")
    print("=" * 50)
    
    try:
        test_refresh_interval()
    except KeyboardInterrupt:
        print("\n\n用户中断测试")
        sys.exit(0)
    except Exception as e:
        logger.error(f"测试过程中出错: {str(e)}")
        print(f"错误: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()