import requests
import logging
from typing import Optional, Dict
from app.core.config import settings

logger = logging.getLogger(__name__)


class OTPService:
    """OTP service for MSG91 integration"""
    
    def __init__(self):
        self.authkey = settings.MSG91_AUTHKEY
        self.widget_id = settings.MSG91_WIDGET_ID
        self.sender_id = settings.MSG91_SENDER_ID
        self.verify_url = "https://control.msg91.com/api/v5/widget/verifyAccessToken"
    
    def verify_token(self, access_token: str) -> Dict:
        """
        Verify OTP access token from MSG91 widget
        Returns verification result with phone/email if valid
        """
        if not self.authkey:
            logger.error("MSG91 authkey not configured")
            raise ValueError("OTP service not configured")
        
        try:
            payload = {
                "authkey": self.authkey,
                "access-token": access_token
            }
            
            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            response = requests.post(
                self.verify_url,
                json=payload,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            
            result = response.json()
            
            # MSG91 returns success with phone/email in response
            if result.get("type") == "success" or result.get("status") == "success":
                return {
                    "verified": True,
                    "phone": result.get("phone") or result.get("mobile"),
                    "email": result.get("email"),
                    "identifier": result.get("identifier")
                }
            else:
                return {
                    "verified": False,
                    "error": result.get("message", "Verification failed")
                }
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to verify OTP token: {e}")
            raise ValueError(f"OTP verification failed: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in OTP verification: {e}")
            raise ValueError(f"OTP verification error: {str(e)}")


otp_service = OTPService()
