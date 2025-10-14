import adafruit_dht
import board
import time

# 初始化DHT传感器（根据你的型号选DHT11或DHT22，引脚对应实际接线）
dht_device = adafruit_dht.DHT22(board.D23)  # 若用DHT11，改成 adafruit_dht.DHT11(board.D4)

try:
    print("正在读取温湿度数据...（按Ctrl+C退出）")
    while True:
        temperature = dht_device.temperature
        humidity = dht_device.humidity
        if temperature is not None and humidity is not None:
            print(f"温度: {temperature:.1f}°C, 湿度: {humidity:.1f}%")
        else:
            print("读取数据失败，重试中...")
        time.sleep(2)  # 每2秒读一次
except KeyboardInterrupt:
    print("\n测试结束")
finally:
    dht_device.exit()
