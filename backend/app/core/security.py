"""
Security Utilities Module
==========================
Handles authentication security: password hashing, JWT token generation/verification.

Why this module exists:
- Centralizes all security operations for consistency
- Uses industry-standard libraries (passlib, python-jose)
- Provides reusable security functions across the application

Key Concepts:
1. Password Hashing: Never store plain passwords, use bcrypt
2. JWT Tokens: Stateless authentication without server-side sessions
3. Access/Refresh Tokens: Short-lived access, long-lived refresh for security
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings


# =============================================================================
# Password Hashing Configuration
# =============================================================================
# Why bcrypt: Industry standard, designed for password hashing, slow by design
# Why slow: Makes brute-force attacks impractical (takes time per attempt)
pwd_context = CryptContext(
    schemes=["bcrypt"],  # Hashing algorithm
    deprecated="auto"  # Automatically handle deprecated schemes
)


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    How it works:
    1. Generates a random salt (prevents rainbow table attacks)
    2. Combines salt + password
    3. Hashes with bcrypt algorithm
    4. Returns salt + hash combined (so we can verify later)
    
    Args:
        password: Plain text password from user
    
    Returns:
        Hashed password string (includes salt)
    
    Usage:
        hashed = hash_password("user_password_123")
        # Store 'hashed' in database, never the plain password
    
    Security Notes:
    - Never log or print passwords
    - Never store plain text passwords
    - Each hash includes unique salt (same password → different hashes)
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash.
    
    How it works:
    1. Extracts salt from the hashed password
    2. Hashes the provided plain password with that salt
    3. Compares the two hashes in constant time
    
    Args:
        plain_password: Password user just entered
        hashed_password: Hash from database
    
    Returns:
        True if password matches, False otherwise
    
    Usage:
        if verify_password(user_input, db_user.hashed_password):
            # Password correct, allow login
        else:
            # Password incorrect, deny access
    
    When called:
    - During user login
    - When user changes password (verify old password)
    - Any authentication check
    """
    return pwd_context.verify(plain_password, hashed_password)


# =============================================================================
# JWT Token Functions
# =============================================================================
def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token.
    
    How JWT works:
    1. Take payload data (user info)
    2. Add expiration time
    3. Sign with SECRET_KEY
    4. Encode as Base64 string
    
    Why JWT:
    - Stateless: No server-side session storage needed
    - Self-contained: All info in the token itself
    - Verifiable: Signature proves token wasn't tampered with
    
    Args:
        data: Payload to encode (usually {"sub": user_id})
        expires_delta: Optional custom expiration time
    
    Returns:
        Encoded JWT token string
    
    Token Structure:
        header.payload.signature
        Example: eyJhbGc.eyJzdWI.SflKxw
    
    Usage:
        token = create_access_token({"sub": user.id})
        # Send this token to client
        # Client includes it in Authorization header for future requests
    
    When to create new tokens:
    - User login (create both access and refresh)
    - Refresh token used (create new access token)
    """
    to_encode = data.copy()
    
    # Set expiration time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    # Add expiration to payload
    to_encode.update({
        "exp": expire,  # Standard JWT expiration claim
        "iat": datetime.utcnow(),  # Issued at time
        "type": "access"  # Custom claim to identify token type
    })
    
    # Encode and sign the token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    return encoded_jwt


def create_refresh_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT refresh token.
    
    Why separate refresh tokens:
    - Security: If access token is stolen, it expires quickly
    - User experience: Users don't need to re-login frequently
    - Access tokens are short-lived (30 min), refresh tokens longer (7 days)
    
    How the refresh flow works:
    1. User logs in → receives access + refresh tokens
    2. Access token expires after 30 min
    3. Frontend uses refresh token to get new access token
    4. No need to ask user for password again
    5. Refresh token eventually expires → user must re-login
    
    Args:
        data: Payload to encode (usually {"sub": user_id})
        expires_delta: Optional custom expiration time
    
    Returns:
        Encoded JWT refresh token string
    
    Storage:
    - Access token: Memory or localStorage (short-lived, less risky)
    - Refresh token: HttpOnly cookie (more secure, can't be accessed by JS)
    
    Usage:
        refresh = create_refresh_token({"sub": user.id})
        # Store in secure HttpOnly cookie
        # Client uses this to get new access tokens
    """
    to_encode = data.copy()
    
    # Refresh tokens live longer than access tokens
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"  # Mark as refresh token
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Decode and verify a JWT token.
    
    How verification works:
    1. Decode the Base64 token
    2. Verify signature using SECRET_KEY
    3. Check expiration time
    4. Return payload if valid
    
    Args:
        token: JWT token string to decode
    
    Returns:
        Token payload if valid, None if invalid/expired
    
    Security checks performed:
    1. Signature validation (prevents tampering)
    2. Expiration check (prevents old token use)
    3. Algorithm check (prevents algorithm substitution attacks)
    
    Usage:
        payload = decode_token(token_from_header)
        if payload:
            user_id = payload.get("sub")
            # Token valid, proceed
        else:
            # Token invalid/expired, deny access
    
    Common failures:
    - Token expired: User needs to refresh or re-login
    - Invalid signature: Token was tampered with
    - Malformed token: Not a valid JWT
    
    When called:
    - Every authenticated API request
    - Token refresh endpoint
    - Any operation requiring authentication
    """
    try:
        # Decode and verify the token
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        # Token is invalid, expired, or tampered with
        return None


def verify_token_type(payload: Dict[str, Any], expected_type: str) -> bool:
    """
    Verify the token is of the expected type.
    
    Why: Prevent using refresh tokens as access tokens and vice versa
    
    Args:
        payload: Decoded token payload
        expected_type: "access" or "refresh"
    
    Returns:
        True if token type matches, False otherwise
    
    Usage:
        if verify_token_type(payload, "refresh"):
            # OK to use for token refresh
        else:
            # Wrong token type, reject
    """
    return payload.get("type") == expected_type
