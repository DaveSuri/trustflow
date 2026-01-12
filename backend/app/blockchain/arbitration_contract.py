from typing import Optional
from app.blockchain.web3_client import get_web3_client
from app.core.config import settings
import logging
import json

logger = logging.getLogger(__name__)


# Simplified ABI for Arbitration contract
ARBITRATION_CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "uint256", "name": "disputeId", "type": "uint256"},
            {"internalType": "string", "name": "decision", "type": "string"}
        ],
        "name": "logDecision",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "disputeId", "type": "uint256"}],
        "name": "getDecision",
        "outputs": [{"internalType": "string", "name": "", "type": "string"}],
        "stateMutability": "view",
        "type": "function"
    }
]


class ArbitrationContract:
    """Interface for Arbitration smart contract"""
    
    def __init__(self):
        self.web3 = get_web3_client()
        if settings.ARBITRATION_CONTRACT_ADDRESS:
            self.contract = self.web3.get_contract(
                settings.ARBITRATION_CONTRACT_ADDRESS,
                ARBITRATION_CONTRACT_ABI
            )
        else:
            self.contract = None
            logger.warning("ARBITRATION_CONTRACT_ADDRESS not set, contract operations disabled")
    
    def log_decision(self, dispute_id: int, decision: dict) -> Optional[str]:
        """Log arbitration decision on blockchain"""
        if not self.contract:
            logger.warning("Contract not initialized, skipping blockchain log")
            return None
        
        try:
            decision_json = json.dumps(decision)
            tx_hash = self.contract.functions.logDecision(
                dispute_id,
                decision_json
            ).transact()
            
            receipt = self.web3.wait_for_transaction(tx_hash)
            logger.info(f"Arbitration decision logged on blockchain: {tx_hash}")
            return tx_hash
        except Exception as e:
            logger.error(f"Failed to log decision on blockchain: {e}")
            return None
    
    def get_decision(self, dispute_id: int) -> Optional[dict]:
        """Get arbitration decision from blockchain"""
        if not self.contract:
            return None
        
        try:
            decision_json = self.contract.functions.getDecision(dispute_id).call()
            return json.loads(decision_json)
        except Exception as e:
            logger.error(f"Failed to get decision from blockchain: {e}")
            return None


arbitration_contract = ArbitrationContract()
