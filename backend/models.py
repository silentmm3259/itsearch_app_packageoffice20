
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
import datetime

Base = declarative_base()

class SecureUser(Base):
    __tablename__ = 'secure_users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    salt = Column(String, nullable=False)
    role = Column(String, default='guest', nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

class DataCenter(Base):
    __tablename__ = 'datacenters'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    location = Column(String, nullable=False)
    rooms = relationship("Room", back_populates="datacenter")

class Room(Base):
    __tablename__ = 'rooms'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    datacenter_id = Column(Integer, ForeignKey('datacenters.id'))
    datacenter = relationship("DataCenter", back_populates="rooms")
    ip_ranges = relationship("IPRange", back_populates="room")

class IPRange(Base):
    __tablename__ = 'ip_ranges'
    id = Column(Integer, primary_key=True, index=True)
    start_ip = Column(String, nullable=False)
    end_ip = Column(String, nullable=False)
    room_id = Column(Integer, ForeignKey('rooms.id'))
    room = relationship("Room", back_populates="ip_ranges")
