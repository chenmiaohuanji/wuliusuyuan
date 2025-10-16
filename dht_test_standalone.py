import time
import board
import adafruit_dht

# 初始化传感器（确保引脚与你的硬件连接一致）
# 如果你换了GPIO17，就用board.D17
dht_device = adafruit_dht.DHT22(board.D23)

print("开始测试DHT22传感器（按Ctrl+C退出）...")
try:
    while True:
        try:
            temp = dht_device.temperature
            humi = dht_device.humidity
            if temp is not None and humi is not None:
                print(f"温度: {temp:.1f}°C  湿度: {humi:.1f}%")
            else:
                print("读取到空数据，重试中...")
        except RuntimeError as e:
            # DHT传感器常见的通信错误，直接重试
            print(f"通信错误: {e}，重试中...")
        except Exception as e:
            print(f"其他错误: {e}")
            break
        
        time.sleep(2)  # 每2秒读取一次

except KeyboardInterrupt:
    print("\n测试结束")
finally:
    # 清理资源
    dht_device.exit()
    
