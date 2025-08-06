# Authentication System Documentation

## Overview
This document provides an overview of the authentication system, including its components, security features, and usage.

## Components

### 1. Core Authentication (`auth_fixed.py`)
- Implements secure password hashing using PBKDF2 with SHA-256
- Handles user authentication and session management
- Implements account lockout after 5 failed attempts (30-minute lockout)
- Provides methods for user management and authentication

### 2. Database Schema (`secure_users` table)
- Stores user credentials and authentication state
- Tracks failed login attempts and lockout status
- Maintains user roles and permissions

## Security Features

### Password Security
- Uses PBKDF2 with SHA-256 and 100,000 iterations
- Each password has a unique salt
- Passwords are never stored in plaintext

### Account Protection
- 5 failed login attempts trigger a 30-minute lockout
- Automatic lockout expiration
- Secure session management

### Input Validation
- All user inputs are properly sanitized
- Protection against SQL injection
- Secure password requirements enforcement

## Usage

### User Authentication
```python
from auth_fixed import AuthSystem, InvalidCredentials, AccountLocked

auth = AuthSystem()

try:
    # Authenticate user
    user = auth.authenticate("username", "password")
    print(f"Authenticated as {user['username']} (Role: {user['role']})")
    
except InvalidCredentials:
    print("Invalid username or password")
except AccountLocked as e:
    print(f"Account locked until {e.locked_until}")
```

### Checking Account Status
```python
# Check if account is locked
is_locked = auth.is_account_locked("username")
print(f"Account locked: {is_locked}")
```

## Maintenance

### Resetting Admin Password
1. Run `python reset_admin_password.py`
2. Follow the prompts to set a new password

### Unlocking a Locked Account
1. Run `python reset_admin_lockout.py` to reset the admin account
2. For other accounts, use the `_reset_failed_attempts` method

## Testing

### Running Tests
1. Basic authentication test:
   ```
   python test_auth_simple.py
   ```

2. Comprehensive test suite:
   ```
   python test_auth_system.py
   ```

## Security Best Practices
1. Always use HTTPS in production
2. Keep the authentication system up to date
3. Regularly rotate sensitive credentials
4. Monitor authentication logs for suspicious activity
5. Enforce strong password policies

## Troubleshooting

### Common Issues
1. **Account Locked**: Wait for the lockout period to expire or reset the account
2. **Authentication Failures**: Verify username/password and check for account lockout
3. **Database Issues**: Ensure the database file exists and has correct permissions

### Logs
Check `auth.log` for detailed authentication events and errors.

## Support
For issues or questions, contact the system administrator.
