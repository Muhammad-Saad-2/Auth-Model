"""
Redis client initialization and OTP storage/retrieval functions
"""
import redis
import random
import string
from typing import Optional
from backend.config import settings


class RedisService:
    def __init__(self):
        self.redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    
    def generate_otp(self) -> str:
        """Generate a 6-digit OTP"""
        return ''.join(random.choices(string.digits, k=6))
    
    def store_otp(self, email: str, otp: str) -> bool:
        """Store OTP in Redis with TTL"""
        try:
            key = f"otp:{email}"
            # Set OTP with 15-minute expiration (900 seconds)
            self.redis_client.setex(key, settings.otp_expire_minutes * 60, otp)
            return True
        except Exception:
            return False
    
    def get_otp(self, email: str) -> Optional[str]:
        """Retrieve OTP from Redis"""
        try:
            key = f"otp:{email}"
            return self.redis_client.get(key)
        except Exception:
            return None
    
    def delete_otp(self, email: str) -> bool:
        """Delete OTP from Redis"""
        try:
            key = f"otp:{email}"
            self.redis_client.delete(key)
            return True
        except Exception:
            return False
    
    def verify_otp(self, email: str, provided_otp: str) -> bool:
        """Verify OTP against stored value"""
        stored_otp = self.get_otp(email)
        if stored_otp and stored_otp == provided_otp:
            self.delete_otp(email)  # Delete OTP after successful verification
            return True
        return False


# Global Redis service instance
redis_service = RedisService()