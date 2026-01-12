import os
import hashlib
import logging
from typing import Optional, BinaryIO
from pathlib import Path
from app.core.config import settings

logger = logging.getLogger(__name__)


class StorageService:
    """Storage service for evidence files"""
    
    def __init__(self):
        self.storage_type = settings.STORAGE_TYPE
        self.storage_path = Path(settings.STORAGE_PATH)
        
        # Create storage directory if using local storage
        if self.storage_type == "local":
            self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def upload_file(self, file_content: bytes, filename: str, dispute_id: int) -> dict:
        """Upload a file and return metadata"""
        # Generate file hash
        file_hash = hashlib.sha256(file_content).hexdigest()
        
        if self.storage_type == "local":
            # Save to local filesystem
            dispute_dir = self.storage_path / str(dispute_id)
            dispute_dir.mkdir(parents=True, exist_ok=True)
            
            file_path = dispute_dir / filename
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            url = f"/storage/{dispute_id}/{filename}"
        else:
            # S3 upload (not implemented in MVP)
            url = f"s3://{settings.AWS_S3_BUCKET}/{dispute_id}/{filename}"
            logger.warning("S3 storage not implemented, using mock URL")
        
        return {
            "url": url,
            "file_hash": file_hash,
            "size": len(file_content),
            "filename": filename
        }
    
    def compute_hash(self, content: bytes) -> str:
        """Compute SHA-256 hash of content"""
        return hashlib.sha256(content).hexdigest()
    
    def generate_merkle_root(self, hashes: list[str]) -> str:
        """Generate Merkle root from list of hashes"""
        if not hashes:
            return ""
        
        if len(hashes) == 1:
            return hashes[0]
        
        # Simple binary tree Merkle root (simplified for MVP)
        # In production, use a proper Merkle tree library
        current_level = hashes.copy()
        
        while len(current_level) > 1:
            next_level = []
            for i in range(0, len(current_level), 2):
                if i + 1 < len(current_level):
                    combined = current_level[i] + current_level[i + 1]
                    next_level.append(hashlib.sha256(combined.encode()).hexdigest())
                else:
                    next_level.append(current_level[i])
            current_level = next_level
        
        return current_level[0]


storage_service = StorageService()
