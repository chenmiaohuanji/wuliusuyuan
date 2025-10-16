# 物流溯源系统 (Logistics Traceability System)

## 项目简介

这是一个基于Python的物流溯源系统，集成了区块链技术、联邦学习和传感器监控功能，提供完整的物流追踪、数据加密和智能分析能力。系统使用Flask框架构建RESTful API，支持设备注册、物流数据管理、传感器数据采集、区块链数据存储和联邦学习模型训练等功能。

## 主要功能

- **物流数据管理**：支持物流信息的增删改查和状态追踪
- **传感器监控**：集成温湿度、光照、震动和雨滴传感器，实时监测物流环境
- **区块链存储**：使用区块链技术确保数据不可篡改，提供数据验证功能
- **联邦学习**：分布式模型训练，保护数据隐私的同时提升预测能力
- **数据加密**：端到端数据加密，保障数据传输和存储安全
- **RESTful API**：提供完整的API接口，支持前后端分离和第三方集成

## 系统架构

```
├── 前端层
│   └── Web Dashboard
├── API层
│   └── Flask应用
├── 业务逻辑层
│   ├── 物流数据管理
│   ├── 区块链服务
│   ├── 联邦学习服务
│   └── 数据加密服务
└── 数据层
    ├── SQLite数据库
    └── 内存缓存
```

## 项目结构

```
wuliusuyuan-main/
├── app.py              # Flask应用主程序
├── database.py         # 数据库模型和管理模块
├── blockchain.py       # 区块链实现
├── federated_learning.py # 联邦学习实现
├── data_encryption.py  # 数据加密模块
├── logistics_data.py   # 物流数据生成和管理
├── raspberry_sensor_interface.py # 传感器接口
├── requirements.txt    # 项目依赖
├── requirements-dev.txt # 开发环境依赖
├── requirements-pi.txt # 树莓派环境依赖
└── test_api.py         # API测试脚本
```

## 主要更新（2024年6月）

### 1. 数据库模块实现

新增了完整的数据库支持，实现数据持久化存储：

- 创建了`database.py`文件，使用SQLAlchemy ORM实现数据库模型
- 定义了六个核心数据模型：Device、Shipment、SensorData、Block、Transaction和ModelUpdate
- 实现了DatabaseManager类，提供完整的数据库CRUD操作
- 集成事务管理和异常处理机制

### 2. 系统集成升级

更新了`app.py`，将所有API端点从内存存储迁移到数据库存储：

- 更新了`/api/data/shipments`等物流数据API
- 修改了`/api/data/sensors`传感器数据API
- 增强了`/api/blockchain/transactions`区块链交易API
- 更新了`/api/federated/`联邦学习相关API

### 3. 区块链模块增强

修改了`blockchain.py`，实现区块和交易的数据库持久化：

- 支持区块链数据的双重存储（内存+数据库）
- 优化了交易查询性能
- 增强了数据验证机制

### 4. 功能增强

- 实现了联邦学习节点的自动注册和数据库保存
- 添加了模型更新的数据持久化功能
- 集成了传感器数据的数据库存储
- 实现了示例数据的自动初始化

## 安装与部署

### 1. 环境要求

- Python 3.8+
- SQLite 3+
- Flask 2.0+
- SQLAlchemy 2.0+

### 2. 安装依赖

```bash
# 安装基础依赖
pip install -r requirements.txt

# 开发环境
pip install -r requirements-dev.txt

# 树莓派环境
pip install -r requirements-pi.txt
```

### 3. 运行应用

```bash
python app.py
```

应用将在 http://localhost:5001 启动

## API文档

### 物流数据API

- `GET /api/data/shipments` - 获取所有物流数据
- `GET /api/data/shipments/<shipment_id>` - 获取特定物流数据
- `POST /api/data/shipments` - 创建新物流数据
- `PUT /api/data/shipments/<shipment_id>` - 更新物流数据
- `DELETE /api/data/shipments/<shipment_id>` - 删除物流数据

### 传感器数据API

- `POST /api/data/upload` - 上传传感器数据
- `GET /api/data/sensors` - 获取传感器数据
- `GET /api/data/sensors/<shipment_id>` - 获取特定物流的传感器数据

### 区块链API

- `GET /api/blockchain/chain` - 获取完整区块链
- `POST /api/blockchain/transactions` - 添加新交易
- `POST /api/blockchain/mine` - 挖矿
- `GET /api/blockchain/verify` - 验证区块链

### 联邦学习API

- `POST /api/federated/register` - 注册联邦学习节点
- `POST /api/federated/update` - 接收模型更新
- `GET /api/federated/model` - 获取当前模型

## 技术栈

- **后端框架**: Flask
- **ORM**: SQLAlchemy
- **数据库**: SQLite
- **区块链**: 自定义实现
- **联邦学习**: 自定义实现
- **数据加密**: 哈希和对称加密
- **传感器集成**: GPIO（树莓派）

## 注意事项

1. 生产环境部署时，请修改`app.config['SECRET_KEY']`为安全的随机字符串
2. 建议将`app.config['DATABASE_URL']`配置为环境变量
3. 树莓派环境需要安装特定依赖并配置GPIO
4. 数据库文件默认存储为`logistics.db`，请定期备份

## 许可证

MIT License