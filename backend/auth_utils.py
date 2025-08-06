import os
import bcrypt
import jwt
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError

from models import SecureUser, UserRole
from database import get_db
from enhanced_logging import get_logger

# Configure logger
logger = get_logger(__name__)

# JWT Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 hours
REFRESH_TOKEN_EXPIRE_DAYS = 7

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except Exception as e:
        logger.error(f"Password verification failed: {e}")
        return False

def get_password_hash(password: str) -> str:
    """Generate a password hash."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(user_id: int) -> str:
    """Create a JWT refresh token."""
    expires = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode = {"sub": str(user_id), "exp": expires, "type": "refresh"}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db = Depends(get_db)):
    """Get the current authenticated user from the JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Check token type
        if payload.get("type") != "access":
            logger.warning("Invalid token type")
            raise credentials_exception
            
        username: str = payload.get("sub")
        if username is None:
            logger.warning("No username in token")
            raise credentials_exception
            
    except JWTError as e:
        logger.warning(f"JWT validation error: {e}")
        raise credentials_exception
    
    user = db.query(SecureUser).filter(SecureUser.username == username).first()
    if user is None:
        logger.warning(f"User not found: {username}")
        raise credentials_exception
        
    if not user.is_active:
        logger.warning(f"Inactive user attempted login: {username}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    return user

# Role-based access control
def get_current_active_user(current_user: SecureUser = Depends(get_current_user)):
    """Get the current active user."""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

def get_admin_user(current_user: SecureUser = Depends(get_current_user)):
    """Require admin or root role."""
    if current_user.role not in [UserRole.ADMIN, UserRole.ROOT]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    return current_user

def get_root_user(current_user: SecureUser = Depends(get_current_user)):
    """Require root role."""
    if current_user.role != UserRole.ROOT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Root access required"
        )
    return current_user

def get_guest_user(current_user: SecureUser = Depends(get_current_user)):
    """Allow any authenticated user, including guests."""
    return current_user

def log_authentication_attempt(username: str, success: bool, ip_address: str, user_agent: str, db):
    """Log an authentication attempt."""
    from models import AuditLog
    
    try:
        log_entry = AuditLog(
            action="login" if success else "login_failed",
            table_name="secure_users",
            ip_address=ip_address,
            user_agent=user_agent,
            new_values={"username": username, "success": success}
        )
        
        # Try to associate with user if exists
        if success:
            user = db.query(SecureUser).filter(SecureUser.username == username).first()
            if user:
                log_entry.user_id = user.id
                # Update last login time
                user.last_login = datetime.utcnow()
                user.failed_login_attempts = 0
                db.add(user)
        else:
            # Increment failed login attempts
            user = db.query(SecureUser).filter(SecureUser.username == username).first()
            if user:
                log_entry.user_id = user.id
                user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
                # Lock account after 5 failed attempts
                if user.failed_login_attempts >= 5:
                    user.is_active = False
                    log_entry.action = "account_locked"
                db.add(user)
        
        db.add(log_entry)
        db.commit()
        
    except Exception as e:
        logger.error(f"Failed to log authentication attempt: {e}", exc_info=True)
        db.rollback()

def generate_password_reset_token(user_id: int) -> str:
    """Generate a password reset token."""
    expires = datetime.utcnow() + timedelta(hours=1)
    to_encode = {"sub": str(user_id), "exp": expires, "type": "reset"}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_password_reset_token(token: str) -> Optional[int]:
    """Verify a password reset token and return the user ID if valid."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "reset":
            return None
        return int(payload["sub"])
    except (JWTError, KeyError, ValueError):
        return None
