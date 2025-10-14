from cryptography.fernet import Fernet
import hashlib

class DataEncryption:
    """数据加密解密模块，支持对称加密和哈希计算"""
    
    def __init__(self):
        # 生成加密密钥（实际应用中应安全存储）
        self.key = Fernet.generate_key()
        self.cipher_suite = Fernet(self.key)
    
    def encrypt_data(self, data):
        """加密数据"""
        if isinstance(data, str):
            data = data.encode()
        return self.cipher_suite.encrypt(data)
    
    def decrypt_data(self, encrypted_data):
        """解密数据"""
        return self.cipher_suite.decrypt(encrypted_data).decode()
    
    def hash_data(self, data):
        """计算数据的哈希值，用于数据完整性验证"""
        if isinstance(data, str):
            data = data.encode()
        return hashlib.sha256(data).hexdigest()
    
    def get_key(self):
        """获取加密密钥（实际应用中应谨慎使用）"""
        return self.key
    
    def set_key(self, key):
        """设置加密密钥"""
        self.key = key
        self.cipher_suite = Fernet(self.key)
