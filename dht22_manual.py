import RPi.GPIO as GPIO
import time

class DHT22Reader:
    def __init__(self, gpio_pin):
        self.gpio_pin = gpio_pin
        GPIO.setmode(GPIO.BCM)  # 使用BCM引脚编号
        GPIO.setwarnings(False)

    def read_data(self):
        # 准备GPIO引脚
        GPIO.setup(self.gpio_pin, GPIO.OUT)
        
        # 发送起始信号：拉低至少18ms
        GPIO.output(self.gpio_pin, GPIO.LOW)
        time.sleep(0.02)  # 20ms，确保满足最小18ms要求
        GPIO.output(self.gpio_pin, GPIO.HIGH)
        time.sleep(0.00002)  # 20us高电平
        
        # 切换为输入模式，准备接收数据
        GPIO.setup(self.gpio_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
        
        # 读取响应信号
        data = []
        try:
            # 等待传感器响应（低电平）
            timeout = time.time() + 0.1  # 100ms超时
            while GPIO.input(self.gpio_pin) == GPIO.HIGH:
                if time.time() > timeout:
                    return None, None  # 超时
            
            # 传感器响应低电平（约80us）
            while GPIO.input(self.gpio_pin) == GPIO.LOW:
                pass
            
            # 传感器响应高电平（约80us）
            while GPIO.input(self.gpio_pin) == GPIO.HIGH:
                pass
            
            # 读取40位数据（5字节）
            for _ in range(40):
                # 等待低电平结束（约50us）
                while GPIO.input(self.gpio_pin) == GPIO.LOW:
                    pass
                
                # 记录高电平开始时间
                start_time = time.time()
                
                # 等待高电平结束
                while GPIO.input(self.gpio_pin) == GPIO.HIGH:
                    pass
                
                # 计算高电平持续时间（0约26-28us，1约70us）
                high_duration = time.time() - start_time
                data.append(1 if high_duration > 0.00005 else 0)  # 50us作为阈值
                
        except Exception as e:
            print(f"通信错误: {e}")
            return None, None
        
        # 验证数据长度
        if len(data) != 40:
            return None, None
        
        # 转换为字节数据
        bytes_data = []
        for i in range(5):
            byte = 0
            for j in range(8):
                byte = (byte << 1) | data[i*8 + j]
            bytes_data.append(byte)
        
        # 校验和验证
        humidity_high, humidity_low, temp_high, temp_low, checksum = bytes_data
        calculated_checksum = (humidity_high + humidity_low + temp_high + temp_low) & 0xFF
        if calculated_checksum != checksum:
            return None, None
        
        # 计算实际温度和湿度值
        humidity = (humidity_high << 8 | humidity_low) / 10.0
        temperature = (temp_high << 8 | temp_low) / 10.0
        
        # 处理负温度
        if temp_high & 0x80:
            temperature = -temperature
        
        return temperature, humidity

# 测试程序
if __name__ == "__main__":
    # 设置为你实际连接的GPIO引脚（当前是GPIO23）
    dht_reader = DHT22Reader(23)
    print("DHT22手动时序测试（按Ctrl+C退出）...")
    
    try:
        while True:
            temp, humi = dht_reader.read_data()
            if temp is not None and humi is not None:
                print(f"温度: {temp:.1f}°C, 湿度: {humi:.1f}%")
            else:
                print("读取失败，重试中...")
            time.sleep(2)  # 每2秒读取一次
    except KeyboardInterrupt:
        print("\n测试结束")
    finally:
        GPIO.cleanup()  # 清理GPIO资源
    
