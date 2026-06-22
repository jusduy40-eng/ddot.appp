#  www.ddot - Ultimate Program Launcher

Modern, Secure, and Fast Program Launcher with Real-time Sync

## ✨ Features

- 🎨 **Modern UI** - Glassmorphism & Neon Design
- 🔒 **Secure** - Encrypted Storage & HWID Binding
- ⚡ **Fast** - Optimized Performance
- 🔄 **Real-time Sync** - Auto-update every 15 seconds
- 📦 **Easy Deploy** - One-click EXE Build

## 📦 Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Create icon
python create_icon.py

# Build EXE
pyinstaller --onefile --windowed --name "www.ddot" --icon="icon.ico" launcher.py