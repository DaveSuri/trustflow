from typing import Optional
from app.blockchain.web3_client import get_web3_client
from app.core.config import settings
import logging
import json

logger = logging.getLogger(__name__)


# Simplified ABI for Deal contract (will be generated from actual contract)
DEAL_CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "uint256", "name": "dealId", "type": "uint256"},
            {"internalType": "string", "name": "state", "type": "string"}
        ],
        "name": "updateDealState",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "dealId", "type": "uint256"}],
        "name": "getDealState",
        "outputs": [{"internalType": "string", "name": "", "type": "string"}],
        "stateMutability": "view",
        "type": "function"
    }
]


class DealContract:
    """Interface for Deal smart contract"""
    
    def __init__(self):
        self.web3 = get_web3_client()
        if settings.DEAL_CONTRACT_ADDRESS:
            self.contract = self.web3.get_contract(
                settings.DEAL_CONTRACT_ADDRESS,
                DEAL_CONTRACT_ABI
            )
        else:
            self.contract = None
            logger.warning("DEAL_CONTRACT_ADDRESS not set, contract operations disabled")
    
    def update_deal_state(self, deal_id: int, state: dict) -> Optional[str]:
        """Update deal state on blockchain"""
        if not self.contract:
            logger.warning("Contract not initialized, skipping blockchain update")
            return None
        
        try:
            state_json = json.dumps(state)
            tx_hash = self.contract.functions.updateDealState(
                deal_id,
                state_json
            ).transact()
            
            receipt = self.web3.wait_for_transaction(tx_hash)
            logger.info(f"Deal state updated on blockchain: {tx_hash}")
            return tx_hash
        except Exception as e:
            logger.error(f"Failed to update deal state on blockchain: {e}")
            return None
    
    def get_deal_state(self, deal_id: int) -> Optional[dict]:
        """Get deal state from blockchain"""
        if not self.contract:
            return None
        
        try:
            state_json = self.contract.functions.getDealState(deal_id).call()
            return json.loads(state_json)
        except Exception as e:
            logger.error(f"Failed to get deal state from blockchain: {e}")
            return None


deal_contract = DealContract()
