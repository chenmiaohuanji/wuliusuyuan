import RPi.GPIO as GPIO
import time

class DHT22Reader:
    def __init__(self, gpio_pin):
        self.gpio_pin = gpio_pin
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)

    def read_data(self):
        GPIO.setup(self.gpio_pin, GPIO.OUT)
        
        # 调整起始信号：延长低电平时间到25ms（适应部分传感器）
        GPIO.output(self.gpio_pin, GPIO.LOW)
        time.sleep(0.025)  # 从20ms延长到25ms
        GPIO.output(self.gpio_pin, GPIO.HIGH)
        time.sleep(0.00003)  # 高电平从20us延长到30us
        
        GPIO.setup(self.gpio_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
        
        data = []
        try:
            # 延长超时时间到200ms
            timeout = time.time() + 0.2
            while GPIO.input(self.gpio_pin) == GPIO.HIGH:
                if time.time() > timeout:
                    return None, None
            
            while GPIO.input(self.gpio_pin) == GPIO.LOW:
                pass
            
            while GPIO.input(self.gpio_pin) == GPIO.HIGH:
                pass
            
            for _ in range(40):
                while GPIO.input(self.gpio_pin) == GPIO.LOW:
                    pass
                
                start_time = time.time()
                while GPIO.input(self.gpio_pin) == GPIO.HIGH:
                    pass
                
                # 调整高电平阈值到60us（部分传感器需要更高阈值）
                high_duration = time.time() - start_time
                data.append(1 if high_duration > 0.00006 else 0)  # 从50us调整到60us
                
        except Exception as e:
            return None, None
        
        if len(data) != 40:
            return None, None
        
        # 后续数据解析部分保持不变
        bytes_data = []
        for i in range(5):
            byte = 0
            for j in range(8):
                byte = (byte << 1) | data[i*8 + j]
            bytes_data.append(byte)
        
        humidity_high, humidity_low, temp_high, temp_low, checksum = bytes_data
        calculated_checksum = (humidity_high + humidity_low + temp_high + temp_low) & 0xFF
        if calculated_checksum != checksum:
            return None, None
        
        humidity = (humidity_high << 8 | humidity_low) / 10.0
        temperature = (temp_high << 8 | temp_low) / 10.0
        if temp_high & 0x80:
            temperature = -temperature
        
        return temperature, humidity

if __name__ == "__main__":
    dht_reader = DHT22Reader(23)  # 确保引脚正确
    print("调整时序后的DHT22测试（按Ctrl+C退出）...")
    
    try:
        while True:
            temp, humi = dht_reader.read_data()
            if temp is not None and humi is not None:
                print(f"温度: {temp:.1f}°C, 湿度: {humi:.1f}%")
            else:
                print("读取失败，重试中...")
            time.sleep(2)
    except KeyboardInterrupt:
        print("\n测试结束")
    finally:
        GPIO.cleanup()
    
