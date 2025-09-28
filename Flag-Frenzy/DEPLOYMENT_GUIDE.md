# Flag Frenzy CTF - Deployment Guide

## 🚀 Quick Start Deployment on Railway

### Step 1: Prepare Your Repository
1. Fork the CTFd repository: https://github.com/CTFd/CTFd
2. Clone your fork locally
3. Copy the Railway configuration files from this project

### Step 2: Deploy to Railway
1. Sign up at [railway.app](https://railway.app)
2. Connect your GitHub account
3. Create New Project → Deploy from GitHub repo
4. Select your CTFd fork
5. Add PostgreSQL database service

### Step 3: Configure Environment Variables
```env
DATABASE_URL=${{Postgres.DATABASE_URL}}
SECRET_KEY=your-super-secret-random-key-here
UPLOAD_FOLDER=/tmp/uploads
REDIS_URL=redis://redis:6379
REVERSE_PROXY=true
WORKERS=2
```

### Step 4: Import Challenges
1. Access your CTFd admin panel at your Railway URL
2. Complete initial setup (admin account, CTF name, etc.)
3. Enable Team Mode in Config → Accounts
4. Import challenges using the provided challenge data

## 📊 Challenge Categories & Points

### 🔧 General Skills (8 challenges)
- **Easy:** 50-100 points (4 challenges)
- **Medium:** 150-250 points (3 challenges) 
- **Hard:** 400 points (1 challenge)

### 🌐 Network Analysis (7 challenges)
- **Easy:** 50-100 points (3 challenges)
- **Medium:** 150-250 points (3 challenges)
- **Hard:** 400 points (1 challenge)

### 🔍 Forensics (7 challenges)
- **Easy:** 50-100 points (3 challenges)
- **Medium:** 150-250 points (3 challenges)
- **Hard:** 400 points (1 challenge)

### 🕸️ Web Exploitation (7 challenges)
- **Easy:** 50-100 points (3 challenges)
- **Medium:** 150-250 points (3 challenges)
- **Hard:** 400 points (1 challenge)

### ⚙️ Reverse Engineering (7 challenges)
- **Easy:** 50-100 points (3 challenges)
- **Medium:** 150-250 points (3 challenges)
- **Hard:** 400 points (1 challenge)

**Total: 36 challenges, 6,600 points**

## 🎯 Features Enabled

### ✅ Real-time Scoreboard
- Live score updates every 30 seconds
- Team rankings with tie-breaking
- Progress graphs and statistics
- Category-wise scoring breakdown

### ✅ Team Management
- Team creation and joining
- Configurable team sizes (1-5 members)
- Team captain management
- Member invitation system

### ✅ User Registration
- Public registration enabled
- Email verification (optional)
- Account management
- Password recovery

### ✅ Challenge Features
- Multiple categories
- Hint system
- File attachments
- Dynamic scoring options

## 🛠️ Post-Deployment Configuration

### Team Settings
```
Admin Panel → Config → Accounts
- Enable Team Mode: ✅
- Team Size: 1-5 members
- Allow Team Creation: ✅
- Allow Team Joining: ✅
```

### Scoreboard Settings
```
Admin Panel → Config → Visibility
- Scoreboard Visibility: Public
- Score Visibility: Public
- Registration Visibility: Public
```

### Challenge Import Process
1. **Admin Panel → Challenges → Create**
2. **For each challenge:**
   - Set Category (General Skills, Web, etc.)
   - Set Points (50-400 based on difficulty)
   - Add Description and Hints
   - Upload challenge files
   - Set Flag value

## 🏆 Sample Challenge Creation

### Example: Welcome to CTF
```
Name: Welcome to CTF
Category: General Skills
Points: 50
Type: Standard
Description: Welcome to Flag Frenzy CTF! The flag is hidden in this description.
Flag: flag{w3lc0m3_t0_cTF_chall3ng3}
Hint: Look for base64 encoded content.
```

## 📱 Mobile Responsive
Your CTFd deployment will be fully mobile-responsive, allowing participants to:
- View challenges on mobile devices
- Submit flags from smartphones
- Check scoreboard on tablets
- Receive real-time updates

## 🔒 Security Features
- CSRF protection enabled
- Rate limiting on login attempts
- Secure session management
- Input validation and sanitization

## 📈 Analytics & Monitoring
- Built-in statistics dashboard
- User activity tracking
- Challenge solve rates
- Team performance metrics

## 🎉 Your CTF is Ready!

Once deployed, your Flag Frenzy CTF will be available at:
`https://your-project-name.up.railway.app`

### Admin Access
- URL: `https://your-project-name.up.railway.app/admin`
- Use your admin credentials created during setup

### Participant Access
- URL: `https://your-project-name.up.railway.app`
- Users can register and create/join teams

Happy hacking! 🚀🏁