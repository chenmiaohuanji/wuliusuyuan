# 保存为 test_gpio4.py
import RPi.GPIO as GPIO
import time

try:
    GPIO.setmode(GPIO.BCM)  # 使用BCM编号
    GPIO.setup(4, GPIO.IN)  # 尝试设置GPIO4为输入
    print("GPIO4设置为输入成功")
    # 读取引脚状态（测试）
    while True:
        print(f"GPIO4状态: {GPIO.input(4)}")
        time.sleep(1)
except Exception as e:
    print(f"GPIO4操作失败: {e}")
finally:
    GPIO.cleanup()
