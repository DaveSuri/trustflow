from typing import Optional
from app.blockchain.web3_client import get_web3_client
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


# Simplified ABI for Evidence contract
EVIDENCE_CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "uint256", "name": "disputeId", "type": "uint256"},
            {"internalType": "bytes32", "name": "merkleRoot", "type": "bytes32"}
        ],
        "name": "anchorEvidence",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "disputeId", "type": "uint256"}],
        "name": "getEvidenceRoot",
        "outputs": [{"internalType": "bytes32", "name": "", "type": "bytes32"}],
        "stateMutability": "view",
        "type": "function"
    }
]


class EvidenceContract:
    """Interface for Evidence smart contract"""
    
    def __init__(self):
        self.web3 = get_web3_client()
        if settings.EVIDENCE_CONTRACT_ADDRESS:
            self.contract = self.web3.get_contract(
                settings.EVIDENCE_CONTRACT_ADDRESS,
                EVIDENCE_CONTRACT_ABI
            )
        else:
            self.contract = None
            logger.warning("EVIDENCE_CONTRACT_ADDRESS not set, contract operations disabled")
    
    def anchor_evidence(self, dispute_id: int, merkle_root: bytes) -> Optional[str]:
        """Anchor evidence Merkle root on blockchain"""
        if not self.contract:
            logger.warning("Contract not initialized, skipping blockchain anchor")
            return None
        
        try:
            tx_hash = self.contract.functions.anchorEvidence(
                dispute_id,
                merkle_root
            ).transact()
            
            receipt = self.web3.wait_for_transaction(tx_hash)
            logger.info(f"Evidence anchored on blockchain: {tx_hash}")
            return tx_hash
        except Exception as e:
            logger.error(f"Failed to anchor evidence on blockchain: {e}")
            return None
    
    def get_evidence_root(self, dispute_id: int) -> Optional[bytes]:
        """Get evidence Merkle root from blockchain"""
        if not self.contract:
            return None
        
        try:
            root = self.contract.functions.getEvidenceRoot(dispute_id).call()
            return root
        except Exception as e:
            logger.error(f"Failed to get evidence root from blockchain: {e}")
            return None


evidence_contract = EvidenceContract()
