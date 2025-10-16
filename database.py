from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy import create_engine
from datetime import datetime
import os

# 创建基类
Base = declarative_base()

class Device(Base):
    """设备表，存储树莓派等边缘设备信息"""
    __tablename__ = 'devices'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(String(50), unique=True, nullable=False, index=True)
    location = Column(String(100), nullable=False)
    status = Column(String(20), default='active')
    last_online = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    
    # 关系
    sensor_data = relationship("SensorData", back_populates="device")
    transactions = relationship("Transaction", back_populates="device")

class Shipment(Base):
    """物流信息表，存储物流基本信息"""
    __tablename__ = 'shipments'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    shipment_id = Column(String(50), unique=True, nullable=False, index=True)
    product_type = Column(String(50), nullable=False)
    weight = Column(Float, nullable=False)
    quantity = Column(Integer, nullable=False)
    origin = Column(String(100), nullable=False)
    destination = Column(String(100), nullable=False)
    status = Column(String(20), nullable=False, default='processing')
    transport_type = Column(String(20), nullable=False)
    distance = Column(Float, nullable=False)
    timestamp = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    
    # 关系
    sensor_data = relationship("SensorData", back_populates="shipment")
    transactions = relationship("Transaction", back_populates="shipment")

class SensorData(Base):
    """传感器数据表，存储来自边缘设备的传感器数据"""
    __tablename__ = 'sensor_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(Float, nullable=False, index=True)
    device_id = Column(String(50), ForeignKey('devices.device_id'), nullable=False)
    shipment_id = Column(String(50), ForeignKey('shipments.shipment_id'), nullable=True)
    temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    light_level = Column(Float, nullable=True)
    vibration = Column(Boolean, nullable=True)
    vibration_timestamp = Column(Float, nullable=True)
    rain_value = Column(Float, nullable=True)
    has_rain = Column(Boolean, nullable=True)
    location = Column(String(100), nullable=True)
    data_hash = Column(String(128), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    
    # 关系
    device = relationship("Device", back_populates="sensor_data")
    shipment = relationship("Shipment", back_populates="sensor_data")

class Block(Base):
    """区块链区块表，存储区块链信息"""
    __tablename__ = 'blocks'
    
    id = Column(Integer, primary_key=True)
    index = Column(Integer, unique=True, nullable=False)
    timestamp = Column(Float, nullable=False)
    data = Column(JSON, nullable=False)
    previous_hash = Column(String(128), nullable=False)
    hash = Column(String(128), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.now)
    
    # 关系
    transactions = relationship("Transaction", back_populates="block")

class Transaction(Base):
    """交易表，存储区块链交易信息"""
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_id = Column(String(128), unique=True, nullable=False, index=True)
    device_id = Column(String(50), ForeignKey('devices.device_id'), nullable=True)
    shipment_id = Column(String(50), ForeignKey('shipments.shipment_id'), nullable=True)
    block_id = Column(Integer, ForeignKey('blocks.id'), nullable=True)
    timestamp = Column(Float, nullable=False)
    data = Column(JSON, nullable=False)
    data_hash = Column(String(128), nullable=False)
    status = Column(String(20), default='pending')
    created_at = Column(DateTime, default=datetime.now)
    
    # 关系
    device = relationship("Device", back_populates="transactions")
    shipment = relationship("Shipment", back_populates="transactions")
    block = relationship("Block", back_populates="transactions")

class ModelUpdate(Base):
    """模型更新表，存储联邦学习模型更新信息"""
    __tablename__ = 'model_updates'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    node_id = Column(String(50), nullable=False)
    model_name = Column(String(100), nullable=False)
    weights = Column(JSON, nullable=False)
    bias = Column(JSON, nullable=True)
    timestamp = Column(Float, nullable=False)
    accuracy = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.now)

class DatabaseManager:
    """数据库管理器，处理数据库连接和操作"""
    
    def __init__(self, db_url='sqlite:///logistics.db'):
        self.engine = create_engine(db_url)
        Base.metadata.create_all(self.engine)
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
    
    def add_shipment(self, shipment_data):
        """添加物流信息"""
        try:
            # 检查是否已存在
            existing = self.session.query(Shipment).filter_by(shipment_id=shipment_data['shipment_id']).first()
            if existing:
                return existing.id
            
            shipment = Shipment(**shipment_data)
            self.session.add(shipment)
            self.session.commit()
            return shipment.id
        except Exception as e:
            self.session.rollback()
            raise e
    
    def get_shipment(self, shipment_id):
        """获取物流信息"""
        return self.session.query(Shipment).filter_by(shipment_id=shipment_id).first()
    
    def get_all_shipments(self):
        """获取所有物流信息"""
        return self.session.query(Shipment).all()
    
    def update_shipment_status(self, shipment_id, status, location=None):
        """更新物流状态"""
        try:
            shipment = self.get_shipment(shipment_id)
            if shipment:
                shipment.status = status
                if location:
                    shipment.destination = location
                self.session.commit()
                return True
            return False
        except Exception as e:
            self.session.rollback()
            raise e
    
    def add_sensor_data(self, sensor_data):
        """添加传感器数据"""
        try:
            # 确保设备存在
            device = self.session.query(Device).filter_by(device_id=sensor_data['device_id']).first()
            if not device:
                device = Device(
                    device_id=sensor_data['device_id'],
                    location=sensor_data.get('location', 'unknown'),
                    last_online=datetime.now()
                )
                self.session.add(device)
                self.session.flush()
            
            # 如果有物流ID，确保物流记录存在
            if 'shipment_id' in sensor_data:
                shipment = self.get_shipment(sensor_data['shipment_id'])
                if not shipment:
                    # 如果物流记录不存在，可以选择创建或跳过
                    # 这里选择跳过，只记录传感器数据
                    pass
            
            sensor_record = SensorData(**sensor_data)
            self.session.add(sensor_record)
            self.session.commit()
            return sensor_record.id
        except Exception as e:
            self.session.rollback()
            raise e
    
    def add_block(self, block_data):
        """添加区块链区块"""
        try:
            block = Block(**block_data)
            self.session.add(block)
            self.session.commit()
            return block.id
        except Exception as e:
            self.session.rollback()
            raise e
    
    def add_transaction(self, transaction_data):
        """添加交易"""
        try:
            # 确保设备存在
            if 'device_id' in transaction_data and transaction_data['device_id']:
                device = self.session.query(Device).filter_by(device_id=transaction_data['device_id']).first()
                if not device:
                    device = Device(
                        device_id=transaction_data['device_id'],
                        location='unknown',
                        last_online=datetime.now()
                    )
                    self.session.add(device)
                    self.session.flush()
            
            transaction = Transaction(**transaction_data)
            self.session.add(transaction)
            self.session.commit()
            return transaction.id
        except Exception as e:
            self.session.rollback()
            raise e
    
    def add_model_update(self, model_update_data):
        """添加模型更新"""
        try:
            model_update = ModelUpdate(**model_update_data)
            self.session.add(model_update)
            self.session.commit()
            return model_update.id
        except Exception as e:
            self.session.rollback()
            raise e
    
    def close(self):
        """关闭数据库连接"""
        self.session.close()

# 数据库操作工具函数
def init_database(db_url='sqlite:///logistics.db'):
    """初始化数据库"""
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    print(f"数据库初始化完成: {db_url}")
    return DatabaseManager(db_url)

# 导出必要的类和函数
__all__ = ['DatabaseManager', 'init_database', 'Shipment', 'SensorData', 'Device', 'Block', 'Transaction', 'ModelUpdate']