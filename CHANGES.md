# 物流溯源系统变更记录

## 2024年6月 - 数据库模块实现

### 新增文件

#### database.py
- 创建了完整的数据库模块，使用SQLAlchemy ORM
- 定义了六个核心数据模型：
  - `Device`: 设备信息模型，存储设备ID、位置、状态等
  - `Shipment`: 物流信息模型，存储物流数据、状态、产品类型等
  - `SensorData`: 传感器数据模型，存储温湿度、光照、震动等数据
  - `Block`: 区块链区块模型，存储区块信息
  - `Transaction`: 区块链交易模型，存储交易数据
  - `ModelUpdate`: 联邦学习模型更新模型
- 实现了`DatabaseManager`类，提供完整的数据库操作：
  - 数据库初始化和连接管理
  - 所有模型的增删改查操作
  - 事务管理和异常处理

### 修改文件

#### app.py
- 导入数据库模块：`import database as db_module`
- 初始化数据库管理器：`db_manager = db_module.DatabaseManager(app.config['DATABASE_URL'])`
- 初始化数据库表：`db_manager.init_db()`
- 更新所有API端点，从内存存储迁移到数据库：
  - `/api/data/shipments` - 物流数据CRUD接口
  - `/api/data/sensors` - 传感器数据接口
  - `/api/data/verify` - 物流数据验证接口
  - `/api/federated/register` - 联邦学习节点注册
  - `/api/federated/update` - 模型更新接收
  - `/api/data/upload` - 传感器数据上传
- 添加示例数据自动初始化功能：`init_sample_data()`

#### blockchain.py
- 修改`Blockchain`类构造函数，支持传入数据库管理器：`def __init__(self, db_manager=None)`
- 添加区块数据持久化：
  - 创世区块保存到数据库
  - 新区块挖矿后保存到数据库
- 添加交易数据持久化：
  - 新交易添加时保存到数据库
  - 交易状态更新（pending -> confirmed）
- 优化查询性能：
  - 优先从数据库获取交易历史
  - 支持按物流ID查询交易记录

### 功能增强

1. **数据持久化**：
   - 系统重启后数据不会丢失
   - 支持数据备份和恢复

2. **事务管理**：
   - 实现数据库事务，确保数据一致性
   - 异常处理和回滚机制

3. **性能优化**：
   - 优化查询逻辑，减少内存占用
   - 支持大数据量处理

4. **兼容性**：
   - 保持原有API接口不变，向后兼容
   - 支持内存和数据库双重存储

5. **错误处理**：
   - 添加详细的日志记录
   - 完善的异常捕获和处理

### 数据库结构

```sql
-- Device表
CREATE TABLE device (
    id INTEGER NOT NULL, 
    device_id VARCHAR NOT NULL, 
    location VARCHAR, 
    status VARCHAR, 
    last_online DATETIME, 
    PRIMARY KEY (id), 
    UNIQUE (device_id)
);

-- Shipment表
CREATE TABLE shipment (
    id INTEGER NOT NULL, 
    shipment_id VARCHAR NOT NULL, 
    product_type VARCHAR, 
    weight FLOAT, 
    origin VARCHAR, 
    destination VARCHAR, 
    status VARCHAR, 
    current_location VARCHAR, 
    temperature FLOAT, 
    humidity FLOAT, 
    created_at DATETIME, 
    updated_at DATETIME, 
    PRIMARY KEY (id), 
    UNIQUE (shipment_id)
);

-- SensorData表
CREATE TABLE sensor_data (
    id INTEGER NOT NULL, 
    timestamp FLOAT, 
    device_id VARCHAR, 
    shipment_id VARCHAR, 
    temperature FLOAT, 
    humidity FLOAT, 
    light_level FLOAT, 
    vibration BOOLEAN, 
    location VARCHAR, 
    data_hash VARCHAR, 
    PRIMARY KEY (id), 
    FOREIGN KEY(shipment_id) REFERENCES shipment (shipment_id)
);

-- Block表
CREATE TABLE block (
    id INTEGER NOT NULL, 
    index INTEGER, 
    transactions TEXT, 
    timestamp FLOAT, 
    previous_hash VARCHAR, 
    nonce INTEGER, 
    hash VARCHAR NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (hash)
);

-- Transaction表
CREATE TABLE transaction (
    id INTEGER NOT NULL, 
    transaction_id VARCHAR NOT NULL, 
    shipment_id VARCHAR, 
    data TEXT, 
    timestamp FLOAT, 
    status VARCHAR, 
    PRIMARY KEY (id), 
    UNIQUE (transaction_id)
);

-- ModelUpdate表
CREATE TABLE model_update (
    id INTEGER NOT NULL, 
    node_id VARCHAR, 
    model_name VARCHAR, 
    weights TEXT, 
    bias TEXT, 
    timestamp FLOAT, 
    accuracy FLOAT, 
    PRIMARY KEY (id)
);
```

### 迁移指南

1. 确保安装了SQLAlchemy：`pip install sqlalchemy`
2. 运行应用时，系统会自动创建数据库表
3. 第一次运行时，会自动生成示例数据
4. 现有数据会在系统启动时从数据库加载

### 注意事项

1. 数据库默认使用SQLite，文件名为`logistics.db`
2. 生产环境建议迁移到PostgreSQL或MySQL
3. 定期备份数据库文件以防止数据丢失
4. 对于大数据量，建议优化索引和查询语句