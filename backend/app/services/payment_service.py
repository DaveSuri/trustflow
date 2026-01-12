from typing import Optional, Dict
from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime
from app.models.payment import Payment, PaymentStatus
from app.models.deal import Deal, DealStatus
from app.models.deal_state import DealState
from app.integrations.bank import bank_integration
from app.blockchain.deal_contract import deal_contract
import json
import logging

logger = logging.getLogger(__name__)


class PaymentService:
    """Service for payment and escrow management"""
    
    @staticmethod
    def initiate_payment(
        db: Session,
        deal_id: int,
        client_phone: str
    ) -> Payment:
        """Initiate payment for a deal"""
        deal = db.query(Deal).filter(Deal.id == deal_id).first()
        if not deal:
            raise ValueError("Deal not found")
        
        if deal.status != DealStatus.ACCEPTED:
            raise ValueError(f"Deal must be accepted before funding. Current status: {deal.status}")
        
        # Check if payment already exists
        existing_payment = db.query(Payment).filter(
            Payment.deal_id == deal_id,
            Payment.status.in_([PaymentStatus.PENDING, PaymentStatus.INITIATED])
        ).first()
        
        if existing_payment:
            return existing_payment
        
        # Initiate payment with bank
        try:
            payment_response = bank_integration.initiate_payment(
                deal_id=deal_id,
                amount=deal.total_amount,
                client_phone=client_phone,
                description=f"TrustFlow Deal {deal_id}"
            )
        except Exception as e:
            logger.error(f"Failed to initiate payment: {e}")
            raise ValueError(f"Failed to initiate payment: {str(e)}")
        
        # Create payment record
        payment = Payment(
            deal_id=deal_id,
            amount=deal.total_amount,
            upi_transaction_id=payment_response.get("transaction_id"),
            status=PaymentStatus.INITIATED,
            bank_reference=payment_response.get("transaction_id")
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)
        
        return payment
    
    @staticmethod
    def confirm_payment(
        db: Session,
        transaction_id: str,
        bank_reference: str
    ) -> Payment:
        """Confirm payment after webhook from bank"""
        payment = db.query(Payment).filter(
            Payment.upi_transaction_id == transaction_id
        ).first()
        
        if not payment:
            raise ValueError(f"Payment not found for transaction: {transaction_id}")
        
        if payment.status == PaymentStatus.COMPLETED:
            return payment  # Idempotent
        
        # Verify with bank
        try:
            verification = bank_integration.verify_payment(transaction_id)
            if not verification.get("verified"):
                raise ValueError("Payment verification failed")
        except Exception as e:
            logger.error(f"Payment verification failed: {e}")
            payment.status = PaymentStatus.FAILED
            db.commit()
            raise
        
        # Update payment status
        payment.status = PaymentStatus.COMPLETED
        payment.bank_reference = bank_reference
        payment.completed_at = datetime.utcnow()
        db.commit()
        
        # Update deal status
        deal = db.query(Deal).filter(Deal.id == payment.deal_id).first()
        if deal:
            deal.status = DealStatus.FUNDED
            deal.funded_at = datetime.utcnow()
            db.commit()
            
            # Log on blockchain
            try:
                state_snapshot = {
                    "deal_id": deal.id,
                    "status": deal.status.value,
                    "funded_at": deal.funded_at.isoformat(),
                    "amount": str(deal.total_amount)
                }
                tx_hash = deal_contract.update_deal_state(deal.id, state_snapshot)
                if tx_hash:
                    deal_state = DealState(
                        deal_id=deal.id,
                        blockchain_tx_hash=tx_hash,
                        state_snapshot=json.dumps(state_snapshot)
                    )
                    db.add(deal_state)
                    db.commit()
            except Exception as e:
                logger.warning(f"Failed to log payment on blockchain: {e}")
        
        db.refresh(payment)
        return payment
    
    @staticmethod
    def process_refund(
        db: Session,
        deal_id: int,
        amount: Decimal,
        reason: str
    ) -> Payment:
        """Process refund for a deal"""
        deal = db.query(Deal).filter(Deal.id == deal_id).first()
        if not deal:
            raise ValueError("Deal not found")
        
        payment = db.query(Payment).filter(
            Payment.deal_id == deal_id,
            Payment.status == PaymentStatus.COMPLETED
        ).first()
        
        if not payment:
            raise ValueError("No completed payment found for this deal")
        
        # Process refund with bank
        try:
            refund_response = bank_integration.process_refund(
                deal_id=deal_id,
                amount=amount,
                bank_reference=payment.bank_reference,
                reason=reason
            )
        except Exception as e:
            logger.error(f"Failed to process refund: {e}")
            raise ValueError(f"Failed to process refund: {str(e)}")
        
        # Update payment status
        payment.status = PaymentStatus.REFUNDED
        payment.refund_reference = refund_response.get("refund_id")
        db.commit()
        db.refresh(payment)
        
        return payment
    
    @staticmethod
    def release_funds(
        db: Session,
        deal_id: int,
        amount: Decimal,
        provider_account: str
    ) -> Dict:
        """Release funds from escrow to provider"""
        deal = db.query(Deal).filter(Deal.id == deal_id).first()
        if not deal:
            raise ValueError("Deal not found")
        
        payment = db.query(Payment).filter(
            Payment.deal_id == deal_id,
            Payment.status == PaymentStatus.COMPLETED
        ).first()
        
        if not payment:
            raise ValueError("No completed payment found for this deal")
        
        # Release funds with bank
        try:
            release_response = bank_integration.release_funds(
                deal_id=deal_id,
                amount=amount,
                provider_account=provider_account,
                bank_reference=payment.bank_reference
            )
        except Exception as e:
            logger.error(f"Failed to release funds: {e}")
            raise ValueError(f"Failed to release funds: {str(e)}")
        
        return release_response


payment_service = PaymentService()
