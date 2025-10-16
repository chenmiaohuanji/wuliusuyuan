# 保存为 test_gpio4.py
import RPi.GPIO as GPIO
import time

try:
    GPIO.setmode(GPIO.BCM)  # 使用BCM编号
    GPIO.setup(23, GPIO.IN)  # 尝试设置GPIO4为输入
    print("GPIO23设置为输入成功")
    # 读取引脚状态（测试）
    while True:
        print(f"GPIO23状态: {GPIO.input(23)}")
        time.sleep(1)
except Exception as e:
    print(f"GPIO23操作失败: {e}")
finally:
    GPIO.cleanup()
