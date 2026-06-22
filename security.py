"""
Security Module - Anti-Crack & Encryption
"""
import os
import ctypes
import subprocess
import hashlib
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class SecurityManager:
    def __init__(self):
        self.hwid = self._get_hwid()
        self.encryption_key = self._generate_encryption_key()
        self.cipher = Fernet(self.encryption_key)
        
    def _get_hwid(self):
        """ดึง Hardware ID"""
        try:
            cmd = 'wmic csproduct get uuid'
            result = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL)
            uuid = result.decode('utf-8').strip().split('\n')[-1].strip()
            cpu_id = os.environ.get('PROCESSOR_IDENTIFIER', '')
            computer_name = os.environ.get('COMPUTERNAME', '')
            hwid_string = f"{uuid}|{cpu_id}|{computer_name}"
            hwid_hash = hashlib.sha256(hwid_string.encode()).hexdigest()[:32]
            return hwid_hash.upper()
        except:
            fallback = f"{os.environ.get('COMPUTERNAME', 'UNKNOWN')}|{os.getpid()}"
            return hashlib.sha256(fallback.encode()).hexdigest()[:32].upper()
    
    def _generate_encryption_key(self):
        """สร้าง encryption key"""
        password = self.hwid.encode()
        salt = b'www.ddot.salt.2026'
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(password))
    
    def encrypt_data(self, data):
        """เข้ารหัส"""
        try:
            encrypted = self.cipher.encrypt(data.encode())
            return base64.urlsafe_b64encode(encrypted).decode()
        except:
            return data
    
    def decrypt_data(self, encrypted_data):
        """ถอดรหัส"""
        try:
            decoded = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted = self.cipher.decrypt(decoded)
            return decrypted.decode()
        except:
            return encrypted_data
    
    def verify_hwid(self, stored_hwid):
        """ตรวจสอบ HWID"""
        return self.hwid == stored_hwid
    
    def get_hwid_display(self):
        """แสดง HWID"""
        return f"{self.hwid[:8]}-{self.hwid[8:16]}-{self.hwid[16:24]}-{self.hwid[24:]}"


class SecurityValidator:
    @staticmethod
    def validate_environment():
        """ตรวจสอบสภาพแวดล้อม"""
        try:
            kernel32 = ctypes.windll.kernel32
            if kernel32.IsDebuggerPresent():
                return False, "Debugger detected"
            return True, "OK"
        except:
            return True, "OK"
    
    @staticmethod
    def validate_key_format(key):
        """ตรวจสอบรูปแบบ key"""
        if not key:
            return False, "Key cannot be empty"
        if not key.startswith("DDOT-") and not key.startswith("ADMIN-"):
            return False, "Invalid format. Must start with DDOT- or ADMIN-"
        if len(key) < 10:
            return False, "Key too short"
        return True, "Valid"