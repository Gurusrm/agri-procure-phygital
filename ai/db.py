import os
from sqlalchemy import create_engine, Column, Integer, String, LargeBinary, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from cryptography.fernet import Fernet
from datetime import datetime

# --- ENCRYPTION SETUP ---
KEY_FILE = "secret.key"

# Generate key if it doesn't exist
if not os.path.exists(KEY_FILE):
    with open(KEY_FILE, "wb") as key_file:
        key_file.write(Fernet.generate_key())

# Load the encryption key
with open(KEY_FILE, "rb") as key_file:
    ENCRYPTION_KEY = key_file.read()

cipher_suite = Fernet(ENCRYPTION_KEY)

def encrypt_data(data: str) -> str:
    """Encrypts string returning a base64 encoded string"""
    if not data: return ""
    return cipher_suite.encrypt(data.encode()).decode()

def decrypt_data(data: str) -> str:
    """Decrypts base64 encoded string back to plaintext"""
    if not data: return ""
    try:
        return cipher_suite.decrypt(data.encode()).decode()
    except Exception as e:
        # Fallback in case data was somehow saved as plaintext during migration
        print(f"Warning: Decryption failed for {data}, returning raw.")
        return data

# --- DATABASE ENGINE SETUP ---
# SQLite file will be created locally
DATABASE_URL = "sqlite:///./agriprocure.db"

# connect_args ensures thread safety for SQLite in FastAPI
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- DATABASE MODELS ---

class FarmerStateDB(Base):
    __tablename__ = "farmer_states"
    
    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(String, unique=True, index=True)
    
    # Encrypted Fields
    enc_name = Column(String)
    enc_crop = Column(String)
    
    # Standard Fields
    status = Column(String)
    verified_qty = Column(Integer, default=0)
    verified_grade = Column(String)
    ussd_timestamp = Column(String)
    ipfs_cid = Column(String)
    escrow_tx = Column(String)
    delivery_ts = Column(String)

    # Helper methods to transparently handle encryption
    def set_name(self, name: str):
        self.enc_name = encrypt_data(name)
        
    def get_name(self) -> str:
        return decrypt_data(self.enc_name)

    def set_crop(self, crop: str):
        self.enc_crop = encrypt_data(crop)
        
    def get_crop(self) -> str:
        return decrypt_data(self.enc_crop)

class UploadDB(Base):
    __tablename__ = "uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    cid = Column(String, unique=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    data = Column(LargeBinary)

# Generate Tables
Base.metadata.create_all(bind=engine)
