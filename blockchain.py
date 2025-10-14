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
    
    def __init__(self):
        self.chain: List[Block] = []
        self.pending_transactions: List[Dict[str, Any]] = []
        self.create_genesis_block()
    
    def create_genesis_block(self) -> None:
        """创建创世区块"""
        genesis_block = Block(0, time(), {"message": "Genesis Block"}, "0")
        self.chain.append(genesis_block)
    
    @property
    def last_block(self) -> Block:
        """获取链中最后一个区块"""
        return self.chain[-1]
    
    def add_transaction(self, transaction: Dict[str, Any]) -> int:
        """添加交易到待处理列表"""
        self.pending_transactions.append(transaction)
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
