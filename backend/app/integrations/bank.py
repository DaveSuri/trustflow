import requests
import logging
from typing import Optional, Dict
from decimal import Decimal
from datetime import datetime
from app.core.config import settings

logger = logging.getLogger(__name__)


class BankIntegration:
    """Mock bank integration for MVP (with real API interface structure)"""
    
    def __init__(self):
        self.api_url = settings.BANK_API_URL
        self.api_key = settings.BANK_API_KEY
        self.escrow_account = settings.BANK_ESCROW_ACCOUNT
    
    def initiate_payment(
        self,
        deal_id: int,
        amount: Decimal,
        client_phone: str,
        description: str
    ) -> Dict:
        """
        Initiate UPI payment request
        Returns payment link and transaction reference
        """
        # Mock implementation - in production, this would call actual bank API
        if not settings.BANK_API_KEY:
            logger.warning("Bank API not configured, using mock payment")
            # Return mock response
            return {
                "payment_link": f"upi://pay?pa={self.escrow_account}&pn=TrustFlow&am={amount}&cu=INR&tn=Deal-{deal_id}",
                "transaction_id": f"TXN{deal_id}{int(datetime.utcnow().timestamp())}",
                "status": "pending",
                "expires_at": datetime.utcnow().isoformat()
            }
        
        # Real API call (structure only - not implemented in MVP)
        try:
            payload = {
                "amount": str(amount),
                "account": self.escrow_account,
                "description": description,
                "client_phone": client_phone,
                "deal_id": deal_id,
                "callback_url": f"{settings.API_V1_STR}/payments/webhook"
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                f"{self.api_url}/payments/initiate",
                json=payload,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to initiate payment: {e}")
            raise
    
    def verify_payment(self, transaction_id: str) -> Dict:
        """Verify payment status with bank"""
        if not settings.BANK_API_KEY:
            # Mock verification
            return {
                "transaction_id": transaction_id,
                "status": "completed",
                "verified": True
            }
        
        try:
            headers = {"Authorization": f"Bearer {self.api_key}"}
            response = requests.get(
                f"{self.api_url}/payments/{transaction_id}/verify",
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to verify payment: {e}")
            raise
    
    def process_refund(
        self,
        deal_id: int,
        amount: Decimal,
        bank_reference: str,
        reason: str
    ) -> Dict:
        """Process refund to client"""
        if not settings.BANK_API_KEY:
            # Mock refund
            return {
                "refund_id": f"REF{deal_id}{int(datetime.utcnow().timestamp())}",
                "status": "initiated",
                "amount": str(amount)
            }
        
        try:
            payload = {
                "deal_id": deal_id,
                "amount": str(amount),
                "bank_reference": bank_reference,
                "reason": reason
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                f"{self.api_url}/refunds",
                json=payload,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to process refund: {e}")
            raise
    
    def release_funds(
        self,
        deal_id: int,
        amount: Decimal,
        provider_account: str,
        bank_reference: str
    ) -> Dict:
        """Release funds from escrow to provider"""
        if not settings.BANK_API_KEY:
            # Mock release
            return {
                "release_id": f"REL{deal_id}{int(datetime.utcnow().timestamp())}",
                "status": "completed",
                "amount": str(amount)
            }
        
        try:
            payload = {
                "deal_id": deal_id,
                "amount": str(amount),
                "to_account": provider_account,
                "from_account": self.escrow_account,
                "bank_reference": bank_reference,
                "description": f"Payment release for Deal {deal_id}"
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                f"{self.api_url}/escrow/release",
                json=payload,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to release funds: {e}")
            raise


bank_integration = BankIntegration()
