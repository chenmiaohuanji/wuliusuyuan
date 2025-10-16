# 树莓派4B 64位物流追踪系统实现 - 详细步骤指南

本文档提供从零开始在树莓派4B 64位系统上实现物流追踪系统的详细步骤，包含所有命令和配置细节。

## 一、硬件准备

### 1.1 所需硬件清单
- 树莓派4B（至少4GB内存推荐）
- DHT22温湿度传感器（AM2302）
- BH1750光照传感器（I2C接口）
- 震动传感器模块
- 面包板
- 公对公杜邦线（约10根）
- 公对母杜邦线（约5根）
- 5V电源适配器（给树莓派供电）
- SD卡（至少32GB）

## 二、树莓派系统准备

### 2.1 安装64位Raspberry Pi OS
1. 在电脑上访问 [Raspberry Pi官方网站](https://www.raspberrypi.com/software/)
2. 下载并安装Raspberry Pi Imager
3. 打开Imager，选择：
   - 操作系统：Raspberry Pi OS (64-bit)（选择带桌面的版本）
   - 存储：选择你的SD卡
4. 点击"设置"（小齿轮图标），配置：
   - 启用SSH（使用密码认证）
   - 设置用户名和密码（例如：pi/raspberry）
   - 配置无线网络（如果你打算使用WiFi）
5. 点击"写入"，等待完成
6. 将SD卡插入树莓派，连接电源启动

### 2.2 初始系统配置
1. 通过SSH连接树莓派（推荐使用PuTTY或Windows Terminal）：
   ```bash
   ssh pi@raspberrypi.local  # 或使用树莓派的IP地址
   ```
2. 输入你设置的密码
3. 更新系统包：
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```
4. 安装必要的基础工具：
   ```bash
   sudo apt install -y git python3-pip python3-dev python3-venv build-essential
   ```

### 2.3 启用I2C接口（用于BH1750传感器）
1. 运行配置工具：
   ```bash
   sudo raspi-config
   ```
2. 使用方向键导航到：
   - Interface Options > I2C > Yes
   - 按Enter键启用
   - 选择Finish退出配置工具
3. 重启树莓派：
   ```bash
   sudo reboot
   ```

### 2.4 验证I2C接口（重启后）
1. 重新SSH连接树莓派
2. 安装I2C工具：
   ```bash
   sudo apt install -y i2c-tools
   ```
3. 检查I2C设备（暂时不会看到BH1750，因为还没连接）：
   ```bash
   sudo i2cdetect -y 1
   ```
   正常情况下会显示一个网格（无设备时都是`--`）

## 三、硬件连接

### 3.1 传感器连接（非常重要，请仔细核对）

**1. DHT22温湿度传感器连接：**
- 传感器引脚排列（从左到右，带网格面朝向自己）：
  - 第1脚（VCC）→ 树莓派3.3V（物理引脚1）
  - 第2脚（DATA）→ 树莓派GPIO4（BCM4，物理引脚7）
  - 第3脚（NC）→ 悬空（不连接）
  - 第4脚（GND）→ 树莓派GND（物理引脚9）
- **重要**：在DATA和VCC之间连接一个4.7KΩ或10KΩ的上拉电阻

**2. BH1750光照传感器连接：**
- VCC → 树莓派3.3V（物理引脚36旁边的3.3V）
- GND → 树莓派GND（物理引脚34）
- SCL → 树莓派GPIO3（SCL1，物理引脚5）
- SDA → 树莓派GPIO2（SDA1，物理引脚3）

**3. 震动传感器连接：**
- VCC → 树莓派3.3V（物理引脚17）
- GND → 树莓派GND（物理引脚20）
- DOUT → 树莓派GPIO17（BCM17，物理引脚11）

### 3.2 连接验证
1. 连接所有传感器后，检查BH1750是否被检测到：
   ```bash
   sudo i2cdetect -y 1
   ```
   如果连接正确，应该在网格中看到`23`（BH1750的I2C地址）

## 四、项目文件和依赖安装

### 4.1 克隆项目（或复制文件）
1. 在树莓派上创建项目目录：
   ```bash
   mkdir -p ~/projects/logistics-traceability-system
   cd ~/projects/logistics-traceability-system
   ```
2. 如果有Git仓库，克隆项目：
   ```bash
   git clone <项目仓库URL> .
   ```
   或者从电脑复制文件（使用SCP命令示例）：
   ```bash
   # 在电脑的命令提示符中执行（不是树莓派上）
   scp -r d:\develop\HenuTest\logistics-traceability-system/* pi@raspberrypi.local:~/projects/logistics-traceability-system/
   ```

### 4.2 创建Python虚拟环境
1. 创建并激活虚拟环境：
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # 激活虚拟环境
   ```
2. 升级pip：
   ```bash
   pip install --upgrade pip
   ```

### 4.3 安装树莓派依赖包
1. 确保在虚拟环境中执行以下命令
2. 安装RPi.GPIO（树莓派GPIO库）：
   ```bash
   pip install RPi.GPIO==0.7.0
   ```
3. 安装Adafruit DHT库（用于DHT22传感器）：
   ```bash
   pip install adafruit-circuitpython-dht
   ```
4. 安装smbus2（用于I2C通信）：
   ```bash
   pip install smbus2
   ```
5. 安装Flask和其他必要包：
   ```bash
   pip install Flask==2.0.1 dash==2.0.0 pandas==1.3.0 numpy==1.21.0 requests
   ```
6. 或者直接从requirements-pi.txt安装：
   ```bash
   pip install -r requirements-pi.txt
   ```

### 4.4 安装系统依赖（支持Adafruit库）
```bash
sudo apt install -y libgpiod2
```

## 五、代码配置

### 5.1 配置树莓派主程序
1. 编辑`pi_main.py`文件：
   ```bash
   nano pi_main.py
   ```
2. 修改以下内容（根据你的情况）：
   - `device_id`: 设置为你的设备唯一标识符
   - `location`: 设置为设备当前位置
   - `API_BASE_URL`: 如果后端运行在另一台电脑上，修改为对应IP，例如：
     ```python
     API_BASE_URL = "http://192.168.1.100:5001/api"  # 替换为你的后端IP
     ```
3. 按Ctrl+O保存，Ctrl+X退出

### 5.2 配置后端API（如果在同一设备运行）
1. 确保`app.py`中已经添加了接收传感器数据的API端点（我们之前已经添加）
2. 可以保持默认配置，默认监听在`http://localhost:5001`

## 六、运行系统

### 6.1 启动后端服务（方法一：同一设备）
1. 在树莓派上打开一个新的终端窗口
2. 进入项目目录并激活虚拟环境：
   ```bash
   cd ~/projects/logistics-traceability-system
   source venv/bin/activate
   ```
3. 启动Flask后端：
   ```bash
   python app.py
   ```

### 6.2 启动后端服务（方法二：不同设备）
1. 在你的电脑上启动后端：
   ```bash
   cd d:\develop\HenuTest\logistics-traceability-system
   python app.py
   ```
2. 确保你的电脑和树莓派在同一网络下
3. 在树莓派的`pi_main.py`中配置正确的API地址

### 6.3 启动树莓派传感器服务
1. 在树莓派上打开另一个终端窗口
2. 进入项目目录并激活虚拟环境：
   ```bash
   cd ~/projects/logistics-traceability-system
   source venv/bin/activate
   ```
3. 运行树莓派主程序：
   ```bash
   python pi_main.py
   ```

### 6.4 查看运行状态
- 正常运行时，树莓派终端会显示数据收集和上传的日志
- 检查日志文件获取详细信息：
  ```bash
  tail -f pi_logistics.log
  ```

## 七、常见问题排查

### 7.1 传感器读取失败
- **DHT22问题**：
  - 检查上拉电阻是否连接
  - 确保接线正确，特别是DATA线
  - 尝试重新连接传感器

- **BH1750问题**：
  - 再次运行`sudo i2cdetect -y 1`检查是否检测到设备
  - 检查I2C接线是否正确
  - 确保SCL和SDA没有接反

### 7.2 无法连接到API
- 检查网络连接：
  ```bash
  ping 192.168.x.x  # 替换为API服务器IP
  ```
- 检查API是否正常运行：
  ```bash
  curl http://192.168.x.x:5001/api/data/shipments
  ```
- 确保防火墙没有阻止连接

### 7.3 Python依赖错误
- 如果出现导入错误，确保在正确的虚拟环境中运行
- 检查依赖是否正确安装：
  ```bash
  pip list
  ```
- 尝试重新安装有问题的包

## 八、设置系统自启动（可选）

### 8.1 创建系统服务
1. 创建服务文件：
   ```bash
   sudo nano /etc/systemd/system/logistics-sensor.service
   ```
2. 添加以下内容（根据你的路径调整）：
   ```
   [Unit]
   Description=Logistics Traceability Sensor Service
   After=network.target

   [Service]
   User=pi
   WorkingDirectory=/home/pi/projects/logistics-traceability-system
   ExecStart=/home/pi/projects/logistics-traceability-system/venv/bin/python /home/pi/projects/logistics-traceability-system/pi_main.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```
3. 启用并启动服务：
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable logistics-sensor.service
   sudo systemctl start logistics-sensor.service
   ```
4. 检查服务状态：
   ```bash
   sudo systemctl status logistics-sensor.service
   ```

## 九、硬件扩展建议

### 9.1 添加GPS模块
如果需要位置追踪，可以添加GPS模块：
- 推荐：Neo-6M GPS模块
- 连接方式：通过UART接口连接
- 需要安装gpsd和python-gpsd库

### 9.2 添加OLED显示屏
可以添加小型OLED显示屏实时显示传感器数据：
- 推荐：SSD1306 128x64 I2C OLED显示屏
- 安装：`pip install adafruit-circuitpython-ssd1306`

---

通过以上详细步骤，即使是小白用户也能成功在树莓派4B 64位系统上实现物流追踪系统。如果遇到任何问题，请仔细检查每一步的配置，并参考错误日志进行排查。