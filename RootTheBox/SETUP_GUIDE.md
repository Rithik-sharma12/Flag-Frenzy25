# RootTheBox Manual Setup Guide

## Prerequisites
1. Python 3.8+ installed
2. SQLite or MySQL database
3. Memcached (optional but recommended)

## Setup Steps

### 1. Install Python Dependencies
```bash
# Install compatible versions
pip install tornado==6.2
pip install sqlalchemy==1.4.53  
pip install alembic
pip install PyMySQL
pip install python-dateutil
pip install defusedxml
pip install netaddr
pip install python-resize-image
pip install requests
pip install msal
```

### 2. Create Configuration
```bash
python rootthebox.py --update
```

### 3. Setup Database
```bash
python rootthebox.py --setup
```

### 4. Start Application
```bash
python rootthebox.py --start
```

## Alternative: Use CTFd Instead

Since RootTheBox has some dependency conflicts with newer Python versions, 
you might want to continue with CTFd which we already have working.

## RootTheBox vs CTFd Comparison

### RootTheBox Features:
✅ Real-time animated scoreboard
✅ Built-in CyberChef integration
✅ Story mode with graphics
✅ Banking system (in-game money)
✅ Botnets and advanced features
✅ Wall of sheep for cracked passwords

### CTFd Features:
✅ More stable and actively maintained
✅ Better plugin ecosystem
✅ Easier deployment options
✅ Better documentation
✅ Railway deployment ready
✅ More community support

## Recommendation

For your Flag Frenzy CTF, I recommend using **CTFd** because:
1. It's more stable and maintained
2. Easier to deploy on Railway
3. Better community support
4. Our challenges are already prepared for CTFd

You can always experiment with RootTheBox later once the dependency issues are resolved.