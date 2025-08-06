
import os
import hashlib
import bcrypt
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, status, Query, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from pydantic import BaseModel, validator
from sqlalchemy.orm import Session

# Local imports
from database import SessionLocal, init_db, get_db
from models import Base, SecureUser, DataCenter, Room, IPRange
from enhanced_logging import get_logger

# Initialize Database and App
init_db()
app = FastAPI(title="ITSearch Web App", description="Web version of the IT Search application.")
logger = get_logger(__name__)

# --- Middleware (CORS must be first) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    try:
        response = await call_next(request)
        logger.info(f"Response status code: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"Unhandled exception for {request.url}: {e}", exc_info=True)
        return JSONResponse(status_code=500, content={"detail": "Internal Server Error"})

# --- Pydantic Schemas (with validation) ---
class UserBase(BaseModel):
    username: str
    role: str
    is_active: bool = True

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    created_at: datetime
    last_login: Optional[datetime]
    class Config:
        orm_mode = True

class DataCenterBase(BaseModel):
    name: str
    location: str

class DataCenterOut(DataCenterBase):
    id: int
    class Config:
        orm_mode = True

class RoomBase(BaseModel):
    name: str
    datacenter_id: int
    floor: int
    corridor: int
    room_number: str

    @validator('room_number')
    def validate_room_number(cls, v, values, **kwargs):
        if not v.isdigit() or len(v) != 3:
            raise ValueError('Room number must be 3 digits')
        if 'floor' in values and v[0] != str(values['floor']):
            raise ValueError('Room number does not match floor')
        if 'corridor' in values and v[1] != str(values['corridor']):
            raise ValueError('Room number does not match corridor')
        return v

class RoomOut(RoomBase):
    id: int
    class Config:
        orm_mode = True

class IPRangeBase(BaseModel):
    start_ip: str
    end_ip: str
    room_id: int

class IPRangeOut(IPRangeBase):
    id: int
    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str

# --- Authentication ---
SECRET_KEY = "a_very_secret_key_for_a_secure_application"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None: raise credentials_exception
    except JWTError: raise credentials_exception
    user = db.query(SecureUser).filter(SecureUser.username == username).first()
    if user is None: raise credentials_exception
    return user

# --- Role Checkers ---
def get_admin_user(current_user: SecureUser = Depends(get_current_user)):
    if current_user.role not in ["admin", "root"]:
        raise HTTPException(status_code=403, detail="Admin or Root access required")
    return current_user

def get_root_user(current_user: SecureUser = Depends(get_current_user)):
    if current_user.role != "root":
        raise HTTPException(status_code=403, detail="Root access required")
    return current_user

# --- Password Hashing ---
def get_password_hash(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password, hashed_password):
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# --- Endpoints ---
@app.post("/token", response_model=Token)
def login_for_access_token(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    user = db.query(SecureUser).filter(SecureUser.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    user.last_login = datetime.utcnow()
    db.commit()

    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/me", response_model=UserOut)
def read_users_me(current_user: SecureUser = Depends(get_current_user)):
    return current_user

# --- User Management (Root Only) ---
@app.get("/users", response_model=List[UserOut])
def get_users(db: Session = Depends(get_db), current_user: SecureUser = Depends(get_root_user)):
    return db.query(SecureUser).filter(SecureUser.username != 'ROOT').all()

# --- DataCenter CRUD ---
@app.get("/datacenters", response_model=List[DataCenterOut])
def get_datacenters(db: Session = Depends(get_db), current_user: SecureUser = Depends(get_current_user)):
    return db.query(DataCenter).all()

@app.post("/datacenters", response_model=DataCenterOut)
def create_datacenter(dc: DataCenterBase, db: Session = Depends(get_db), current_user: SecureUser = Depends(get_admin_user)):
    if db.query(DataCenter).filter(DataCenter.name == dc.name).first():
        raise HTTPException(status_code=400, detail="DataCenter name already exists")
    db_dc = DataCenter(name=dc.name, location=dc.location)
    db.add(db_dc)
    db.commit()
    db.refresh(db_dc)
    return db_dc

# Add other CRUD endpoints for Room and IPRange here...
