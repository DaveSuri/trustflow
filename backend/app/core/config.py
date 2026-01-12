from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    model_config = {"env_file": ".env", "case_sensitive": True}
    # App settings
    PROJECT_NAME: str = "TrustFlow"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Blockchain
    POLYGON_RPC_URL: str = ""  # Must be set via environment variable
    POLYGON_PRIVATE_KEY: str = ""  # Must be set via environment variable
    DEAL_CONTRACT_ADDRESS: str = ""
    EVIDENCE_CONTRACT_ADDRESS: str = ""
    ARBITRATION_CONTRACT_ADDRESS: str = ""
    
    # Storage
    STORAGE_TYPE: str = "local"  # local or s3
    STORAGE_PATH: str = "./storage"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_S3_BUCKET: str = ""
    AWS_REGION: str = "ap-south-1"
    
    # Bank Integration
    BANK_API_URL: str = "https://api.bank.com/v1"
    BANK_API_KEY: str = ""
    BANK_ESCROW_ACCOUNT: str = ""
    
    # Redis (for background jobs)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # OTP Service (MSG91)
    MSG91_AUTHKEY: str = ""
    MSG91_WIDGET_ID: str = ""
    MSG91_SENDER_ID: str = "TRUSTF"
    OTP_PROVIDER: str = "msg91"  # msg91, textlocal, twilio


settings = Settings()
