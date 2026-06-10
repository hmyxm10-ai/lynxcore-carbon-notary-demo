import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple, Union

from utils.hash_utils import sha256_hash


class LocalBlockchain:
    def __init__(self, chain_path: Union[str, Path]):
        self.chain_path = Path(chain_path)
        self.chain_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.chain_path.exists():
            self._write_chain([self._create_genesis_block()])

    def load_chain(self) -> List[dict]:
        with self.chain_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def add_block(self, record: dict) -> dict:
        chain = self.load_chain()
        previous_block = chain[-1]
        block = self._create_block(
            index=len(chain),
            record=record,
            previous_hash=previous_block["block_hash"],
        )
        chain.append(block)
        self._write_chain(chain)
        return block

    def find_block_by_record_id(self, record_id: str) -> Optional[dict]:
        for block in self.load_chain():
            record = block.get("record", {})
            if record.get("record_id") == record_id:
                return block
        return None

    def validate_chain(self) -> Tuple[bool, str]:
        chain = self.load_chain()
        for index, block in enumerate(chain):
            expected_hash = self.calculate_block_hash(block)
            if expected_hash != block.get("block_hash"):
                return False, f"区块 {index} 的区块哈希不匹配"
            if index > 0 and block.get("previous_hash") != chain[index - 1].get("block_hash"):
                return False, f"区块 {index} 的前一区块哈希不匹配"
        return True, "链式结构完整"

    def record_options(self) -> List[str]:
        options = []
        for block in self.load_chain():
            record_id = block.get("record", {}).get("record_id")
            if record_id and record_id != "GENESIS":
                options.append(record_id)
        return options

    def _create_genesis_block(self) -> dict:
        record = {
            "record_id": "GENESIS",
            "project_name": "LynxCore Carbon Data Notary Demo",
            "message": "Local genesis block for demo only.",
        }
        return self._create_block(index=0, record=record, previous_hash="0")

    def _create_block(self, index: int, record: dict, previous_hash: str) -> dict:
        timestamp = datetime.now().isoformat(timespec="seconds")
        block_without_hash = {
            "index": index,
            "timestamp": timestamp,
            "record": record,
            "previous_hash": previous_hash,
        }
        return {
            **block_without_hash,
            "block_hash": self.calculate_block_hash(block_without_hash),
        }

    @staticmethod
    def calculate_block_hash(block: dict) -> str:
        payload = {
            "index": block["index"],
            "timestamp": block["timestamp"],
            "record": block["record"],
            "previous_hash": block["previous_hash"],
        }
        return sha256_hash(payload)

    def _write_chain(self, chain: List[dict]) -> None:
        with self.chain_path.open("w", encoding="utf-8") as file:
            json.dump(chain, file, ensure_ascii=False, indent=2)
