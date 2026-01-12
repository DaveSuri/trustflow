from web3 import Web3
from web3.middleware import geth_poa_middleware
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class Web3Client:
    """Web3 client for Polygon network interactions"""
    
    def __init__(self):
        if not settings.POLYGON_RPC_URL:
            raise ValueError("POLYGON_RPC_URL must be set in environment variables")
        
        self.w3 = Web3(Web3.HTTPProvider(settings.POLYGON_RPC_URL))
        
        # Inject PoA middleware for Polygon
        self.w3.middleware_onion.inject(geth_poa_middleware, layer=0)
        
        # Verify connection
        if not self.w3.is_connected():
            raise ConnectionError("Failed to connect to Polygon network")
        
        logger.info(f"Connected to Polygon network. Chain ID: {self.w3.eth.chain_id}")
    
    def get_account(self):
        """Get account from private key"""
        if not settings.POLYGON_PRIVATE_KEY:
            raise ValueError("POLYGON_PRIVATE_KEY must be set in environment variables")
        
        account = self.w3.eth.account.from_key(settings.POLYGON_PRIVATE_KEY)
        return account
    
    def get_balance(self, address: str) -> int:
        """Get balance of an address in wei"""
        address = Web3.to_checksum_address(address)
        return self.w3.eth.get_balance(address)
    
    def send_transaction(self, transaction: dict) -> str:
        """Send a transaction and return transaction hash"""
        account = self.get_account()
        transaction['from'] = account.address
        transaction['nonce'] = self.w3.eth.get_transaction_count(account.address)
        
        # Estimate gas
        transaction['gas'] = self.w3.eth.estimate_gas(transaction)
        transaction['gasPrice'] = self.w3.eth.gas_price
        
        # Sign and send
        signed_txn = self.w3.eth.account.sign_transaction(transaction, account.key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
        
        return tx_hash.hex()
    
    def wait_for_transaction(self, tx_hash: str, timeout: int = 300) -> dict:
        """Wait for transaction receipt"""
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)
        return receipt
    
    def get_contract(self, address: str, abi: list):
        """Get contract instance"""
        address = Web3.to_checksum_address(address)
        return self.w3.eth.contract(address=address, abi=abi)


# Global Web3 client instance
web3_client = None


def get_web3_client() -> Web3Client:
    """Get or create Web3 client instance"""
    global web3_client
    if web3_client is None:
        web3_client = Web3Client()
    return web3_client
