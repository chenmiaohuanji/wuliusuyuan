import ctypes
import time

# 加载Adafruit_DHT的C扩展驱动
try:
    # 尝试加载树莓派专用驱动
    dht_lib = ctypes.CDLL('libAdafruit_DHT.so')
except OSError:
    # 如果找不到共享库，尝试另一个路径
    import sys
    for path in sys.path:
        try:
            dht_lib = ctypes.CDLL(f"{path}/Adafruit_DHT/libAdafruit_DHT.so")
            break
        except OSError:
            continue
    else:
        raise RuntimeError("找不到Adafruit_DHT驱动库")

# 配置传感器类型和引脚
DHT22 = 22  # DHT22传感器类型标识
gpio_pin = 23  # BCM引脚编号

# 定义C函数接口
dht_lib.read.return_type = ctypes.c_int
dht_lib.read.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float)]

print(f"使用底层驱动测试DHT22（GPIO{gpio_pin}），按Ctrl+C退出...")

try:
    while True:
        humidity = ctypes.c_float()
        temperature = ctypes.c_float()
        
        # 直接调用C函数读取数据
        result = dht_lib.read(DHT22, gpio_pin, ctypes.byref(humidity), ctypes.byref(temperature))
        
        if result == 0:  # 0表示读取成功
            print(f"成功读取 - 温度: {temperature.value:.1f}°C, 湿度: {humidity.value:.1f}%")
        else:
            print("读取失败，重试中...")
        
        time.sleep(2)

except KeyboardInterrupt:
    print("\n测试结束")
    
