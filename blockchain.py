import hashlib
import json
from time import time
from typing import List, Dict, Any

class Block:
    """区块链中的区块结构"""
    
    def __init__(self, index: int, timestamp: float, data: Dict[str, Any], previous_hash: str = ""):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        """计算区块的哈希值"""
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        """将区块转换为字典"""
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash
        }


class Blockchain:
    """区块链管理类"""
    
    def __init__(self, db_manager=None):
        self.chain: List[Block] = []
        self.pending_transactions: List[Dict[str, Any]] = []
        self.db_manager = db_manager
        self.create_genesis_block()
    
    def create_genesis_block(self) -> None:
        """创建创世区块"""
        genesis_block = Block(0, time(), {"message": "Genesis Block"}, "0")
        self.chain.append(genesis_block)
        
        # 如果有数据库管理器，将创世区块保存到数据库
        if self.db_manager:
            block_data = {
                "index": genesis_block.index,
                "data": json.dumps(genesis_block.data),
                "timestamp": genesis_block.timestamp,
                "previous_hash": genesis_block.previous_hash,
                "hash": genesis_block.hash
            }
            try:
                self.db_manager.add_block(block_data)
            except Exception as e:
                print(f"保存创世区块到数据库失败: {str(e)}")
    
    @property
    def last_block(self) -> Block:
        """获取链中最后一个区块"""
        return self.chain[-1]
    
    def add_transaction(self, transaction: Dict[str, Any]) -> int:
        """添加交易到待处理列表"""
        self.pending_transactions.append(transaction)
        
        # 如果有数据库管理器，将交易保存到数据库
        if self.db_manager:
            transaction_data = {
                "transaction_id": hashlib.sha256(json.dumps(transaction, sort_keys=True).encode()).hexdigest(),
                "data": json.dumps(transaction),
                "timestamp": transaction.get("timestamp", time()),
                "status": "pending"
            }
            try:
                self.db_manager.add_transaction(transaction_data)
            except Exception as e:
                print(f"保存交易到数据库失败: {str(e)}")
        
        return self.last_block.index + 1
    
    def mine_block(self) -> Block:
        """挖矿：创建新的区块并添加到链中"""
        if not self.pending_transactions:
            return None
            
        new_block = Block(
            index=len(self.chain),
            timestamp=time(),
            data={"transactions": self.pending_transactions},
            previous_hash=self.last_block.hash
        )
        
        # 如果有数据库管理器，将新区块保存到数据库
        if self.db_manager:
            try:
                # 保存区块
                block_data = {
                    "index": new_block.index,
                    "data": json.dumps(new_block.data),
                    "timestamp": new_block.timestamp,
                    "previous_hash": new_block.previous_hash,
                    "hash": new_block.hash
                }
                self.db_manager.add_block(block_data)
                
                # 更新交易状态为已确认
                for transaction in self.pending_transactions:
                    transaction_id = hashlib.sha256(json.dumps(transaction, sort_keys=True).encode()).hexdigest()
                    self.db_manager.update_transaction_status(transaction_id, "confirmed")
            except Exception as e:
                print(f"保存区块和更新交易状态失败: {str(e)}")
        
        self.pending_transactions = []
        self.chain.append(new_block)
        return new_block
    
    def is_chain_valid(self) -> bool:
        """验证区块链的完整性"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # 验证当前区块的哈希
            if current_block.hash != current_block.calculate_hash():
                return False
            
            # 验证与前一个区块的链接
            if current_block.previous_hash != previous_block.hash:
                return False
        
        return True
    
    def get_chain_info(self) -> List[Dict[str, Any]]:
        """获取区块链的完整信息"""
        return [block.to_dict() for block in self.chain]
    
    def find_transaction(self, transaction_id: str) -> Dict[str, Any]:
        """查找特定交易"""
        # 优先从数据库获取，如果有数据库管理器
        if self.db_manager:
            try:
                db_transaction = self.db_manager.get_transaction_by_id(transaction_id)
                if db_transaction:
                    transaction_data = json.loads(db_transaction["data"])
                    if db_transaction["status"] == "confirmed":
                        # 查找对应的区块信息
                        for block in self.chain:
                            for tx in block.data.get("transactions", []):
                                if tx.get("id") == transaction_id:
                                    return {
                                        "transaction": transaction_data,
                                        "block_index": block.index,
                                        "block_hash": block.hash
                                    }
                    else:
                        return {
                            "transaction": transaction_data,
                            "status": "pending"
                        }
            except Exception as e:
                print(f"从数据库获取交易失败: {str(e)}")
        
        # 如果数据库获取失败或没有数据库管理器，则从内存中获取
        for block in self.chain:
            for transaction in block.data.get("transactions", []):
                if transaction.get("id") == transaction_id:
                    return {
                        "transaction": transaction,
                        "block_index": block.index,
                        "block_hash": block.hash
                    }
        # 检查未确认的交易
        for transaction in self.pending_transactions:
            if transaction.get("id") == transaction_id:
                return {
                    "transaction": transaction,
                    "status": "pending"
                }
        return None
    
    def get_transaction_history(self, shipment_id: str) -> List[Dict[str, Any]]:
        """获取指定物流的交易历史"""
        history = []
        
        # 优先从数据库获取，如果有数据库管理器
        if self.db_manager:
            try:
                db_transactions = self.db_manager.get_transactions_by_shipment(shipment_id)
                for tx in db_transactions:
                    history.append(json.loads(tx["data"]))
                return history
            except Exception as e:
                print(f"从数据库获取交易历史失败: {str(e)}")
        
        # 如果数据库获取失败或没有数据库管理器，则从内存中获取
        for block in self.chain:
            for transaction in block.data.get("transactions", []):
                if transaction.get("id") == shipment_id:
                    history.append(transaction)
        return history
