#!/usr/bin/env python3
"""
RootTheBox - Flag Frenzy Edition
Enhanced version with team registration, user management, and authentic RootTheBox interface
"""

import os
import sys
import sqlite3
import json
import tornado.ioloop
import tornado.web
import tornado.escape
from datetime import datetime, timedelta
import hashlib
import secrets
import uuid
import time
from functools import wraps
import shutil
import mimetypes

class DatabaseManager:
    def __init__(self, db_file="rootthebox.db"):
        self.db_file = db_file
        self.init_database()
    
    def init_database(self):
        """Initialize the database with proper schema"""
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT UNIQUE,
                password TEXT NOT NULL,
                team_id INTEGER,
                score INTEGER DEFAULT 0,
                is_admin BOOLEAN DEFAULT 0,
                avatar_url TEXT DEFAULT '/static/images/avatars/default.png',
                created DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (team_id) REFERENCES team(id)
            )
        ''')
        
        # Teams table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS team (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                motto TEXT DEFAULT 'Hack the Planet!',
                money INTEGER DEFAULT 500,
                score INTEGER DEFAULT 0,
                level INTEGER DEFAULT 1,
                avatar_url TEXT DEFAULT '/static/images/teams/default.png',
                created DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Challenges/Boxes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS box (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                operating_system TEXT DEFAULT 'Linux',
                difficulty INTEGER DEFAULT 1,
                flag TEXT,
                value INTEGER DEFAULT 100,
                category TEXT DEFAULT 'General',
                avatar_url TEXT DEFAULT '/static/images/os/linux.png',
                created DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Flags captured table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS flag_capture (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                team_id INTEGER,
                box_id INTEGER,
                captured DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user(id),
                FOREIGN KEY (team_id) REFERENCES team(id),
                FOREIGN KEY (box_id) REFERENCES box(id)
            )
        ''')
        
        # Team join requests table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS team_request (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                team_id INTEGER,
                message TEXT DEFAULT 'Please let me join your team!',
                status TEXT DEFAULT 'pending',
                created DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user(id),
                FOREIGN KEY (team_id) REFERENCES team(id)
            )
        ''')
        
        # Admin sessions table for security
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_session (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                session_token TEXT UNIQUE,
                expires_at DATETIME,
                ip_address TEXT,
                user_agent TEXT,
                created DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user(id)
            )
        ''')
        
        # Admin activity log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT,
                details TEXT,
                ip_address TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES user(id)
            )
        ''')
        
        # Challenge files table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS challenge_file (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                challenge_id INTEGER,
                filename TEXT,
                original_filename TEXT,
                file_size INTEGER,
                file_type TEXT,
                upload_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (challenge_id) REFERENCES box(id)
            )
        ''')
        
        # Competition settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS competition_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_name TEXT UNIQUE,
                setting_value TEXT,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Initialize competition settings
        cursor.execute("INSERT OR IGNORE INTO competition_settings (setting_name, setting_value) VALUES ('competition_started', 'false')")
        cursor.execute("INSERT OR IGNORE INTO competition_settings (setting_name, setting_value) VALUES ('start_time', '')")
        cursor.execute("INSERT OR IGNORE INTO competition_settings (setting_name, setting_value) VALUES ('end_time', '')")
        
        # Check if columns exist and add them if needed
        cursor.execute("PRAGMA table_info(user)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'is_admin' not in columns:
            cursor.execute("ALTER TABLE user ADD COLUMN is_admin BOOLEAN DEFAULT 0")
        if 'avatar_url' not in columns:
            cursor.execute("ALTER TABLE user ADD COLUMN avatar_url TEXT DEFAULT '/static/images/avatars/default.png'")
        
        # Insert default admin user if not exists
        cursor.execute("SELECT COUNT(*) FROM user WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO user (username, email, password, is_admin) 
                VALUES ('admin', 'admin@rootthebox.com', 'rootthebox', 1)
            ''')
            print("✅ Default admin user created: admin/rootthebox")
            
            # Insert sample challenges with RootTheBox style
            challenges = [
                ('Wireshark Analysis', 'Analyze network packets to find suspicious traffic', 'Linux', 1, 'flag{n3tw0rk_tr4ff1c_4n4lys1s}', 150, 'Network traffic analysis'),
                ('Packet Forensics', 'Deep packet inspection and protocol analysis', 'Linux', 2, 'flag{p4ck3t_f0r3ns1cs_m4st3r}', 200, 'Network traffic analysis'),
                ('Memory Dump', 'Analyze memory dump to recover deleted files', 'Windows', 2, 'flag{m3m0ry_f0r3ns1cs}', 225, 'Forensics'),
                ('Disk Recovery', 'Recover hidden data from corrupted disk image', 'Linux', 3, 'flag{d1sk_r3c0v3ry_3xp3rt}', 275, 'Forensics'),
                ('Web Login Bypass', 'Bypass authentication in web application', 'Linux', 1, 'flag{w3b_byp4ss_s1mpl3}', 175, 'Web Exploitation'),
                ('SQL Injection', 'Extract data using SQL injection techniques', 'Linux', 2, 'flag{sql_1nj3ct10n_pwn3d}', 250, 'Web Exploitation'),
                ('Binary Reverse', 'Reverse engineer this compiled binary', 'Linux', 3, 'flag{b1n4ry_r3v3rs3d}', 350, 'Reverse Engineering'),
                ('Basic Linux Skills', 'Demonstrate fundamental Linux command knowledge', 'Linux', 1, 'flag{l1nux_sk1lls_b4s1c}', 100, 'General skills'),
            ]
            
            cursor.executemany('''
                INSERT INTO box (name, description, operating_system, difficulty, flag, value, category)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', challenges)
        else:
            # Update existing admin user
            cursor.execute("UPDATE user SET is_admin = 1 WHERE username = 'admin'")
            print("✅ Updated existing admin user privileges")
        
        conn.commit()
        
        # Verify admin user was created/updated correctly
        cursor.execute("SELECT username, is_admin FROM user WHERE username = 'admin'")
        admin_check = cursor.fetchone()
        if admin_check:
            print(f"✅ Admin user verified: {admin_check[0]}, is_admin = {admin_check[1]}")
        else:
            print("❌ Admin user verification failed!")
        
        conn.close()
    
    def get_connection(self):
        return sqlite3.connect(self.db_file)
    
    def register_user(self, username, email, password):
        """Register a new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO user (username, email, password) 
                VALUES (?, ?, ?)
            ''', (username, email, password))
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return True, user_id
        except sqlite3.IntegrityError:
            conn.close()
            return False, "Username or email already exists"
    
    def authenticate_user(self, username, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT u.id, u.username, u.is_admin, u.team_id, t.name as team_name 
                FROM user u 
                LEFT JOIN team t ON u.team_id = t.id 
                WHERE u.username = ? AND u.password = ?
            ''', (username, password))
            user = cursor.fetchone()
        except sqlite3.OperationalError as e:
            if "no such column: is_admin" in str(e):
                cursor.execute("SELECT id, username, 1, team_id, '' FROM user WHERE username = ? AND password = ?", (username, password))
                user = cursor.fetchone()
            else:
                raise e
        conn.close()
        return user
    
    def authenticate_admin(self, username, password):
        """Separate method for admin authentication with enhanced validation"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # First check if user exists and password matches
        cursor.execute('''
            SELECT id, username, is_admin, email
            FROM user 
            WHERE username = ? AND password = ?
        ''', (username, password))
        
        user = cursor.fetchone()
        conn.close()
        
        if user and user[2] == 1:  # Check if is_admin is True (1)
            print(f"✅ Admin authentication successful for: {username}")
            return user
        else:
            print(f"❌ Admin authentication failed for: {username}")
            if user:
                print(f"   User exists but is_admin = {user[2] if user else 'N/A'}")
            return None
    
    def get_user_by_id(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.id, u.username, u.email, u.team_id, u.score, t.name as team_name
            FROM user u 
            LEFT JOIN team t ON u.team_id = t.id 
            WHERE u.id = ?
        ''', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return user
    
    def create_team(self, team_name, motto, user_id):
        """Create a new team and add the user as first member"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO team (name, motto) 
                VALUES (?, ?)
            ''', (team_name, motto))
            team_id = cursor.lastrowid
            
            # Add user to the team
            cursor.execute('UPDATE user SET team_id = ? WHERE id = ?', (team_id, user_id))
            conn.commit()
            conn.close()
            return True, team_id
        except sqlite3.IntegrityError:
            conn.close()
            return False, "Team name already exists"
    
    def join_team(self, user_id, team_id):
        """Add user to existing team if it has less than 2 members"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check team member count
        cursor.execute('SELECT COUNT(*) FROM user WHERE team_id = ?', (team_id,))
        member_count = cursor.fetchone()[0]
        
        if member_count >= 2:
            conn.close()
            return False, "Team is full (maximum 2 members)"
        
        cursor.execute('UPDATE user SET team_id = ? WHERE id = ?', (team_id, user_id))
        conn.commit()
        conn.close()
        return True, "Successfully joined team"
    
    def get_available_teams(self):
        """Get teams with less than 2 members"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.id, t.name, t.motto, COUNT(u.id) as member_count
            FROM team t 
            LEFT JOIN user u ON t.id = u.team_id 
            GROUP BY t.id, t.name, t.motto
            HAVING member_count < 2
            ORDER BY t.created DESC
        ''')
        teams = cursor.fetchall()
        conn.close()
        return teams
    
    def get_all_teams(self):
        """Get all teams with member information"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.id, t.name, t.motto, t.score, COUNT(u.id) as member_count
            FROM team t 
            LEFT JOIN user u ON t.id = u.team_id 
            GROUP BY t.id, t.name, t.motto, t.score
            ORDER BY t.score DESC, t.created DESC
        ''')
        teams = cursor.fetchall()
        conn.close()
        return teams
    
    def get_challenges(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, name, description, operating_system, difficulty, value, category 
            FROM box ORDER BY difficulty, value
        ''')
        challenges = cursor.fetchall()
        conn.close()
        return challenges
    
    def submit_flag(self, user_id, challenge_id, submitted_flag):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if flag is correct
        cursor.execute("SELECT flag, value FROM box WHERE id = ?", (challenge_id,))
        result = cursor.fetchone()
        
        if result and result[0] == submitted_flag:
            # Check if already captured
            cursor.execute("SELECT id FROM flag_capture WHERE user_id = ? AND box_id = ?", (user_id, challenge_id))
            if not cursor.fetchone():
                # Get user's team
                cursor.execute("SELECT team_id FROM user WHERE id = ?", (user_id,))
                team_id = cursor.fetchone()
                team_id = team_id[0] if team_id else None
                
                # Record the capture
                cursor.execute("INSERT INTO flag_capture (user_id, team_id, box_id) VALUES (?, ?, ?)", 
                             (user_id, team_id, challenge_id))
                
                # Update user and team scores
                cursor.execute("UPDATE user SET score = score + ? WHERE id = ?", (result[1], user_id))
                if team_id:
                    cursor.execute("UPDATE team SET score = score + ? WHERE id = ?", (result[1], team_id))
                
                conn.commit()
                conn.close()
                return True, result[1]
        
        conn.close()
        return False, 0
    
    def get_scoreboard(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.name as team_name, t.score, COUNT(fc.id) as flags_captured,
                   GROUP_CONCAT(u.username, ', ') as members
            FROM team t
            LEFT JOIN user u ON t.id = u.team_id
            LEFT JOIN flag_capture fc ON t.id = fc.team_id
            GROUP BY t.id, t.name, t.score
            ORDER BY t.score DESC, flags_captured DESC
        ''')
        scoreboard = cursor.fetchall()
        conn.close()
        return scoreboard
    
    def create_admin_session(self, user_id, ip_address, user_agent):
        """Create secure admin session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Clean expired sessions
        cursor.execute("DELETE FROM admin_session WHERE expires_at < datetime('now')")
        
        # Generate secure token
        session_token = secrets.token_urlsafe(32)
        expires_at = datetime.now().replace(microsecond=0) + timedelta(hours=2)  # 2-hour session
        
        cursor.execute('''
            INSERT INTO admin_session (user_id, session_token, expires_at, ip_address, user_agent)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, session_token, expires_at, ip_address, user_agent))
        
        conn.commit()
        conn.close()
        return session_token
    
    def validate_admin_session(self, session_token, ip_address):
        """Validate admin session and check IP"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.user_id, u.username, s.expires_at 
            FROM admin_session s
            JOIN user u ON s.user_id = u.id
            WHERE s.session_token = ? AND s.ip_address = ? AND s.expires_at > datetime('now')
        ''', (session_token, ip_address))
        result = cursor.fetchone()
        conn.close()
        return result
    
    def log_admin_action(self, user_id, action, details, ip_address):
        """Log admin actions for security audit"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO admin_log (user_id, action, details, ip_address)
            VALUES (?, ?, ?, ?)
        ''', (user_id, action, details, ip_address))
        conn.commit()
        conn.close()
    
    def add_challenge(self, name, description, category, difficulty, flag, value, hints="", files=None):
        """Add new challenge (admin only)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO box (name, description, category, difficulty, flag, value, operating_system)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, description, category, difficulty, flag, value, "Linux"))
            challenge_id = cursor.lastrowid
            
            # Add challenge files if provided
            if files:
                for file_info in files:
                    cursor.execute('''
                        INSERT INTO challenge_file (challenge_id, filename, original_filename, file_size, file_type)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (challenge_id, file_info['filename'], file_info['original_filename'], 
                          file_info['file_size'], file_info['file_type']))
            
            conn.commit()
            conn.close()
            return True, challenge_id
        except sqlite3.IntegrityError:
            conn.close()
            return False, "Challenge with this name already exists"
    
    def update_challenge(self, challenge_id, name, description, category, difficulty, flag, value):
        """Update existing challenge"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE box SET name=?, description=?, category=?, difficulty=?, flag=?, value=?
            WHERE id=?
        ''', (name, description, category, difficulty, flag, value, challenge_id))
        conn.commit()
        conn.close()
        return True
    
    def delete_challenge(self, challenge_id):
        """Delete challenge and related captures"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM flag_capture WHERE box_id = ?", (challenge_id,))
        cursor.execute("DELETE FROM box WHERE id = ?", (challenge_id,))
        conn.commit()
        conn.close()
        return True
    
    def get_admin_stats(self):
        """Get comprehensive admin statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total users
        cursor.execute("SELECT COUNT(*) FROM user WHERE is_admin = 0")
        total_users = cursor.fetchone()[0]
        
        # Total teams
        cursor.execute("SELECT COUNT(*) FROM team")
        total_teams = cursor.fetchone()[0]
        
        # Total challenges
        cursor.execute("SELECT COUNT(*) FROM box")
        total_challenges = cursor.fetchone()[0]
        
        # Total flag captures
        cursor.execute("SELECT COUNT(*) FROM flag_capture")
        total_captures = cursor.fetchone()[0]
        
        # Recent activity
        cursor.execute('''
            SELECT u.username, fc.captured, b.name
            FROM flag_capture fc
            JOIN user u ON fc.user_id = u.id
            JOIN box b ON fc.box_id = b.id
            ORDER BY fc.captured DESC
            LIMIT 10
        ''')
        recent_activity = cursor.fetchall()
        
        conn.close()
        return {
            'users': total_users,
            'teams': total_teams,
            'challenges': total_challenges,
            'captures': total_captures,
            'recent_activity': recent_activity
        }
    
    def get_challenge_files(self, challenge_id):
        """Get files associated with a challenge"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, filename, original_filename, file_size, file_type
            FROM challenge_file WHERE challenge_id = ?
        ''', (challenge_id,))
        files = cursor.fetchall()
        conn.close()
        return files
    
    def get_all_users(self):
        """Get all users with team information"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.id, u.username, u.email, u.score, u.created, t.name as team_name, u.is_admin
            FROM user u 
            LEFT JOIN team t ON u.team_id = t.id 
            ORDER BY u.score DESC, u.created DESC
        ''')
        users = cursor.fetchall()
        conn.close()
        return users
    
    def get_all_teams_detailed(self):
        """Get detailed team information"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT t.id, t.name, t.motto, t.score, t.created,
                   COUNT(u.id) as member_count,
                   GROUP_CONCAT(u.username, ', ') as members,
                   COUNT(fc.id) as flags_captured
            FROM team t
            LEFT JOIN user u ON t.id = u.team_id
            LEFT JOIN flag_capture fc ON t.id = fc.team_id
            GROUP BY t.id, t.name, t.motto, t.score, t.created
            ORDER BY t.score DESC, flags_captured DESC
        ''')
        teams = cursor.fetchall()
        conn.close()
        return teams
    
    def get_admin_logs(self, limit=50):
        """Get admin activity logs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT al.action, al.details, al.ip_address, al.timestamp, u.username
            FROM admin_log al
            LEFT JOIN user u ON al.user_id = u.id
            ORDER BY al.timestamp DESC
            LIMIT ?
        ''', (limit,))
        logs = cursor.fetchall()
        conn.close()
        return logs
    
    def start_competition(self, start_time, end_time):
        """Start the competition"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE competition_settings SET setting_value = 'true' WHERE setting_name = 'competition_started'")
        cursor.execute("UPDATE competition_settings SET setting_value = ? WHERE setting_name = 'start_time'", (start_time,))
        cursor.execute("UPDATE competition_settings SET setting_value = ? WHERE setting_name = 'end_time'", (end_time,))
        conn.commit()
        conn.close()
    
    def is_competition_active(self):
        """Check if competition is active"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT setting_value FROM competition_settings WHERE setting_name = 'competition_started'")
        result = cursor.fetchone()
        conn.close()
        return result and result[0] == 'true'
    
    def get_competition_stats(self):
        """Get live competition statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get hourly submission stats for last 24 hours
        cursor.execute('''
            SELECT strftime('%H', captured) as hour, COUNT(*) as submissions
            FROM flag_capture 
            WHERE captured >= datetime('now', '-24 hours')
            GROUP BY hour
            ORDER BY hour
        ''')
        hourly_stats = cursor.fetchall()
        
        # Get category completion stats
        cursor.execute('''
            SELECT b.category, COUNT(fc.id) as completions
            FROM box b
            LEFT JOIN flag_capture fc ON b.id = fc.box_id
            GROUP BY b.category
            ORDER BY completions DESC
        ''')
        category_stats = cursor.fetchall()
        
        # Get difficulty completion stats
        cursor.execute('''
            SELECT b.difficulty, COUNT(fc.id) as completions
            FROM box b
            LEFT JOIN flag_capture fc ON b.id = fc.box_id
            GROUP BY b.difficulty
            ORDER BY b.difficulty
        ''')
        difficulty_stats = cursor.fetchall()
        
        conn.close()
        return {
            'hourly': hourly_stats,
            'categories': category_stats,
            'difficulties': difficulty_stats
        }

# Initialize database
db = DatabaseManager()

def admin_required(method):
    """Decorator to require admin authentication"""
    @wraps(method)
    def wrapper(self, *args, **kwargs):
        if not self.current_user:
            self.redirect("/admin/login")
            return
        
        # Check admin session
        admin_token = self.get_secure_cookie("admin_session")
        if not admin_token:
            self.redirect("/admin/login")
            return
        
        # Validate session
        client_ip = self.request.remote_ip
        session_data = db.validate_admin_session(admin_token.decode('utf-8'), client_ip)
        if not session_data:
            self.clear_cookie("admin_session")
            self.redirect("/admin/login")
            return
        
        # Check if user is admin
        user_info = db.get_user_by_id(session_data[0])
        if not user_info:
            self.redirect("/admin/login")
            return
        
        # Store admin info for use in handler
        self.admin_user = {
            'id': session_data[0],
            'username': session_data[1],
            'expires_at': session_data[2]
        }
        
        return method(self, *args, **kwargs)
    return wrapper

class BaseHandler(tornado.web.RequestHandler):
    def get_current_user(self):
        user_id = self.get_secure_cookie("user_id")
        if user_id:
            return user_id.decode('utf-8')
        return None
    
    def get_current_user_info(self):
        if self.current_user:
            return db.get_user_by_id(int(self.current_user))
        return None

class MainHandler(BaseHandler):
    def get(self):
        # Show landing page first, don't redirect to login immediately
        if not self.current_user:
            self.write(self.render_landing_page())
            return
        
        user_info = self.get_current_user_info()
        if not user_info or not user_info[3]:  # No team_id
            self.redirect("/teams")
            return
        
        challenges = db.get_challenges()
        self.write(self.render_dashboard(challenges, user_info))
    
    def render_landing_page(self):
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Root the Box - Flag Frenzy CTF Championship</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Roboto', sans-serif;
                    background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 25%, #ef9a9a 50%, #e57373 75%, #f44336 100%);
                    color: #1a0000; min-height: 100vh; overflow-x: hidden;
                }}
                
                /* Navigation Bar */
                .nav-bar {{
                    position: fixed; top: 0; width: 100%; z-index: 1000;
                    background: rgba(244,67,54,0.95); backdrop-filter: blur(10px);
                    padding: 1rem 2rem; box-shadow: 0 2px 20px rgba(244,67,54,0.3);
                }}
                .nav-content {{
                    display: flex; justify-content: space-between; align-items: center;
                    max-width: 1200px; margin: 0 auto;
                }}
                .nav-logo {{
                    font-family: 'Orbitron', monospace; font-size: 1.5rem; font-weight: 900;
                    color: #fff; text-decoration: none;
                }}
                .nav-links {{
                    display: flex; gap: 2rem;
                }}
                .nav-link {{
                    color: #fff; text-decoration: none; font-weight: 500;
                    padding: 0.5rem 1rem; border-radius: 25px; transition: all 0.3s ease;
                }}
                .nav-link:hover {{
                    background: rgba(255,255,255,0.2); transform: translateY(-2px);
                }}
                
                /* Hero Section */
                .hero-section {{
                    min-height: 100vh; display: flex; align-items: center; justify-content: center;
                    text-align: center; position: relative; padding-top: 80px;
                    background-image: 
                        radial-gradient(circle at 20% 80%, rgba(244,67,54,0.3) 0%, transparent 50%),
                        radial-gradient(circle at 80% 20%, rgba(233,30,99,0.3) 0%, transparent 50%),
                        radial-gradient(circle at 40% 40%, rgba(255,87,34,0.2) 0%, transparent 50%);
                }}
                .hero-content {{
                    max-width: 1000px; padding: 3rem;
                    background: rgba(255,255,255,0.95); border-radius: 30px;
                    box-shadow: 0 20px 60px rgba(244,67,54,0.2);
                    border: 3px solid #f44336;
                }}
                .hero-title {{
                    font-family: 'Orbitron', monospace; font-size: 4.5rem; font-weight: 900;
                    background: linear-gradient(45deg, #d32f2f, #f44336, #ff5722);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    background-clip: text; margin-bottom: 1rem;
                    text-shadow: 2px 2px 4px rgba(244,67,54,0.3);
                }}
                .hero-subtitle {{
                    font-size: 2rem; margin-bottom: 1.5rem; color: #d32f2f;
                    font-weight: 700;
                }}
                .hero-description {{
                    font-size: 1.3rem; margin-bottom: 2rem; color: #333;
                    line-height: 1.8; max-width: 800px; margin-left: auto; margin-right: auto;
                }}
                
                /* CTF Details Section */
                .ctf-details {{
                    background: rgba(255,255,255,0.9); padding: 2rem; border-radius: 20px;
                    margin: 2rem 0; border: 2px solid #f44336;
                }}
                .ctf-info-grid {{
                    display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 1.5rem; margin-bottom: 2rem;
                }}
                .info-card {{
                    background: linear-gradient(135deg, #ffebee, #fce4ec);
                    padding: 1.5rem; border-radius: 15px; text-align: center;
                    border: 2px solid #f48fb1; transition: all 0.3s ease;
                }}
                .info-card:hover {{
                    transform: translateY(-5px); box-shadow: 0 10px 25px rgba(244,67,54,0.2);
                    border-color: #f44336;
                }}
                .info-icon {{ font-size: 2.5rem; margin-bottom: 1rem; }}
                .info-title {{ color: #d32f2f; font-size: 1.2rem; font-weight: 700; margin-bottom: 0.5rem; }}
                .info-desc {{ color: #555; font-size: 0.95rem; line-height: 1.4; }}
                
                /* Action Buttons */
                .action-buttons {{
                    display: flex; gap: 2rem; justify-content: center; flex-wrap: wrap;
                    margin-top: 2rem;
                }}
                .btn-hero {{
                    padding: 1.2rem 3rem; font-size: 1.2rem; font-weight: 700;
                    border: none; border-radius: 50px; cursor: pointer;
                    text-decoration: none; display: inline-flex; align-items: center; gap: 0.5rem;
                    transition: all 0.3s ease; position: relative; overflow: hidden;
                }}
                .btn-primary {{
                    background: linear-gradient(45deg, #f44336, #d32f2f);
                    color: #ffffff; box-shadow: 0 8px 25px rgba(244,67,54,0.4);
                }}
                .btn-primary:hover {{
                    transform: translateY(-3px); box-shadow: 0 12px 35px rgba(244,67,54,0.6);
                    background: linear-gradient(45deg, #d32f2f, #b71c1c);
                }}
                .btn-secondary {{
                    background: #fff; color: #f44336; border: 3px solid #f44336;
                    box-shadow: 0 5px 15px rgba(244,67,54,0.2);
                }}
                .btn-secondary:hover {{
                    background: #f44336; color: #fff; transform: translateY(-3px);
                    box-shadow: 0 8px 25px rgba(244,67,54,0.4);
                }}
                
                /* Features Section */
                .features-section {{
                    padding: 4rem 2rem; background: rgba(255,255,255,0.8);
                    margin: 2rem 0; border-radius: 30px; box-shadow: 0 10px 30px rgba(244,67,54,0.1);
                }}
                .features-title {{
                    text-align: center; font-size: 2.5rem; color: #d32f2f;
                    margin-bottom: 3rem; font-weight: 700;
                }}
                .features-grid {{
                    display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                    gap: 2rem; max-width: 1200px; margin: 0 auto;
                }}
                .feature-card {{
                    background: linear-gradient(135deg, #fff, #ffebee);
                    padding: 2.5rem; border-radius: 20px; text-align: center;
                    border: 2px solid #ffcdd2; transition: all 0.3s ease;
                    box-shadow: 0 5px 15px rgba(244,67,54,0.1);
                }}
                .feature-card:hover {{
                    border-color: #f44336; box-shadow: 0 15px 40px rgba(244,67,54,0.2);
                    transform: translateY(-8px);
                }}
                .feature-icon {{ font-size: 4rem; margin-bottom: 1.5rem; }}
                .feature-title {{ color: #d32f2f; font-size: 1.4rem; margin-bottom: 1rem; font-weight: 700; }}
                .feature-desc {{ color: #666; line-height: 1.6; font-size: 1rem; }}
                
                /* Statistics */
                .stats-section {{
                    background: linear-gradient(135deg, #f44336, #d32f2f);
                    color: #fff; padding: 3rem 2rem; border-radius: 20px;
                    margin: 2rem 0; text-align: center;
                }}
                .stats-grid {{
                    display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 2rem; max-width: 800px; margin: 2rem auto 0;
                }}
                .stat-item {{
                    background: rgba(255,255,255,0.1); padding: 2rem; border-radius: 15px;
                    backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.2);
                }}
                .stat-number {{ font-size: 3rem; font-weight: 900; margin-bottom: 0.5rem; }}
                .stat-label {{ font-size: 1.1rem; opacity: 0.9; }}
                
                /* Floating Elements */
                .floating-elements {{
                    position: absolute; width: 100%; height: 100%; pointer-events: none;
                    overflow: hidden;
                }}
                .floating-element {{
                    position: absolute; color: rgba(244,67,54,0.15); font-size: 2rem;
                    animation: float 6s ease-in-out infinite;
                }}
                @keyframes float {{
                    0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
                    50% {{ transform: translateY(-20px) rotate(10deg); }}
                }}
                
                /* Responsive */
                @media (max-width: 768px) {{
                    .hero-title {{ font-size: 2.8rem; }}
                    .hero-subtitle {{ font-size: 1.5rem; }}
                    .hero-description {{ font-size: 1.1rem; }}
                    .action-buttons {{ flex-direction: column; align-items: center; }}
                    .nav-links {{ display: none; }}
                    .ctf-info-grid {{ grid-template-columns: 1fr; }}
                }}
            </style>
        </head>
        <body>
            <!-- Navigation -->
            <nav class="nav-bar">
                <div class="nav-content">
                    <a href="/" class="nav-logo">🚀 ROOT THE BOX</a>
                    <div class="nav-links">
                        <a href="#about" class="nav-link">About CTF</a>
                        <a href="#challenges" class="nav-link">Challenges</a>
                        <a href="#leaderboard" class="nav-link">Leaderboard</a>
                        <a href="/admin/login" class="nav-link">Admin</a>
                    </div>
                </div>
            </nav>

            <!-- Hero Section -->
            <div class="hero-section">
                <div class="floating-elements">
                    <div class="floating-element" style="top: 10%; left: 10%; animation-delay: 0s;">🔐</div>
                    <div class="floating-element" style="top: 20%; right: 15%; animation-delay: 1s;">🏴‍☠️</div>
                    <div class="floating-element" style="bottom: 30%; left: 20%; animation-delay: 2s;">💻</div>
                    <div class="floating-element" style="bottom: 20%; right: 10%; animation-delay: 3s;">🎯</div>
                    <div class="floating-element" style="top: 50%; left: 5%; animation-delay: 4s;">⚡</div>
                    <div class="floating-element" style="top: 60%; right: 5%; animation-delay: 5s;">🚀</div>
                </div>
                
                <div class="hero-content">
                    <h1 class="hero-title">🚀 ROOT THE BOX</h1>
                    <h2 class="hero-subtitle">FLAG FRENZY CHAMPIONSHIP 2025</h2>
                    <p class="hero-description">
                        Welcome to the most exciting Capture The Flag competition! Test your cybersecurity expertise,
                        solve challenging puzzles, exploit vulnerabilities, and compete with the best hackers worldwide.
                        Join teams, climb the leaderboard, and prove you have what it takes to ROOT THE BOX!
                    </p>
                    
                    <!-- CTF Details -->
                    <div class="ctf-details">
                        <div class="ctf-info-grid">
                            <div class="info-card">
                                <div class="info-icon">📅</div>
                                <h3 class="info-title">Competition Duration</h3>
                                <p class="info-desc">24/7 Ongoing Competition<br>New challenges added weekly</p>
                            </div>
                            <div class="info-card">
                                <div class="info-icon">🏆</div>
                                <h3 class="info-title">Prizes & Recognition</h3>
                                <p class="info-desc">Certificates, Badges & Glory<br>Top performers featured</p>
                            </div>
                            <div class="info-card">
                                <div class="info-icon">👥</div>
                                <h3 class="info-title">Team Format</h3>
                                <p class="info-desc">Solo or Team (Max 2 members)<br>Collaborative problem solving</p>
                            </div>
                            <div class="info-card">
                                <div class="info-icon">🛡️</div>
                                <h3 class="info-title">Skill Levels</h3>
                                <p class="info-desc">Beginner to Expert<br>Multiple difficulty tiers</p>
                            </div>
                        </div>
                    </div>
                    
                    <div class="action-buttons">
                        <a href="/login" class="btn-hero btn-primary">🎯 Start Hacking Now</a>
                        <a href="/register" class="btn-hero btn-secondary">📝 Create Account</a>
                    </div>
                </div>
            </div>
            
            <!-- Statistics -->
            <div class="stats-section">
                <h2>🏆 Competition Statistics</h2>
                <div class="stats-grid">
                    <div class="stat-item">
                        <div class="stat-number">8+</div>
                        <div class="stat-label">Active Challenges</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">5</div>
                        <div class="stat-label">Categories</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">24/7</div>
                        <div class="stat-label">Available</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-number">∞</div>
                        <div class="stat-label">Learning</div>
                    </div>
                </div>
            </div>
            
            <!-- Features Section -->
            <div class="features-section" id="challenges">
                <h2 class="features-title">🎯 Challenge Categories</h2>
                <div class="features-grid">
                    <div class="feature-card">
                        <div class="feature-icon">📊</div>
                        <h3 class="feature-title">Network Traffic Analysis</h3>
                        <p class="feature-desc">Analyze network packets, identify protocols, detect anomalies, and investigate network security incidents</p>
                    </div>
                    <div class="feature-card">
                        <div class="feature-icon">🔍</div>
                        <h3 class="feature-title">Forensics</h3>
                        <p class="feature-desc">Digital forensics, memory analysis, file carving, evidence recovery, and incident investigation</p>
                    </div>
                    <div class="feature-card">
                        <div class="feature-icon">🌐</div>
                        <h3 class="feature-title">Web Exploitation</h3>
                        <p class="feature-desc">SQL injection, XSS, authentication bypasses, OWASP top 10, and modern web vulnerabilities</p>
                    </div>
                    <div class="feature-card">
                        <div class="feature-icon">�</div>
                        <h3 class="feature-title">Reverse Engineering</h3>
                        <p class="feature-desc">Binary analysis, malware dissection, assembly code analysis, and software reverse engineering</p>
                    </div>
                    <div class="feature-card">
                        <div class="feature-icon">🔍</div>
                        <h3 class="feature-title">General Skills</h3>
                        <p class="feature-desc">Basic cybersecurity concepts, Linux commands, scripting, and fundamental hacking techniques</p>
                    </div>

                </div>
            </div>
        </body>
        </html>
        '''
    
    def render_dashboard(self, challenges, user_info):
        challenges_html = ""
        difficulty_colors = {1: '#28a745', 2: '#ffc107', 3: '#dc3545'}
        os_icons = {
            'Linux': '🐧', 'Windows': '🪟', 'Embedded': '🔌', 'macOS': '🍎'
        }
        
        for challenge in challenges:
            difficulty_color = difficulty_colors.get(challenge[4], '#6c757d')
            os_icon = os_icons.get(challenge[3], '💻')
            
            # Get challenge files
            challenge_files = db.get_challenge_files(challenge[0])
            files_html = ""
            if challenge_files:
                files_html = "<div class='challenge-files'><h5>📁 Challenge Files:</h5>"
                for file_info in challenge_files:
                    file_size = f"{file_info[3] / 1024:.1f} KB" if file_info[3] else "Unknown"
                    files_html += f'''
                    <div class="file-download">
                        <a href="/download/{file_info[0]}" class="download-link">
                            📄 {file_info[2]} ({file_size})
                        </a>
                    </div>
                    '''
                files_html += "</div>"
            
            challenges_html += f'''
            <div class="box-item">
                <div class="box-header">
                    <div class="box-os">{os_icon} {challenge[3]}</div>
                    <div class="box-difficulty" style="background-color: {difficulty_color}">
                        {'★' * challenge[4]}
                    </div>
                </div>
                <div class="box-content">
                    <h4>{challenge[1]}</h4>
                    <p class="box-description">{challenge[2]}</p>
                    {files_html}
                    <div class="box-details">
                        <span class="box-category">{challenge[6]}</span>
                        <span class="box-value">${challenge[5]}</span>
                    </div>
                    <form method="post" action="/submit/{challenge[0]}" class="flag-form">
                        <div class="input-group">
                            <input type="text" name="flag" placeholder="flag{{...}}" required>
                            <button type="submit">Submit</button>
                        </div>
                    </form>
                </div>
            </div>
            '''
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Root the Box - Flag Frenzy</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 25%, #ef9a9a 75%, #e57373 100%);
                    color: #1a0000; min-height: 100vh;
                }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(244,67,54,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(244,67,54,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(244,67,54,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(244,67,54,0.5);
                }}
                .back-nav a {{ 
                    color: #fff; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
                @media (max-width: 768px) {{
                    .back-nav {{ left: 10px; padding: 12px; }}
                    .back-nav a {{ font-size: 14px; }}
                }}
                .navbar {{
                    background: rgba(244,67,54,0.95); padding: 1rem 2rem; 
                    display: flex; justify-content: space-between; align-items: center;
                    border-bottom: 2px solid #d32f2f; backdrop-filter: blur(10px);
                    box-shadow: 0 2px 15px rgba(244,67,54,0.3);
                }}
                .navbar-brand {{ font-size: 1.5rem; font-weight: bold; color: #fff; }}
                .navbar-nav {{ display: flex; gap: 2rem; }}
                .nav-link {{ color: #fff; text-decoration: none; padding: 0.5rem 1rem; border-radius: 25px; }}
                .nav-link:hover {{ background: rgba(255,255,255,0.2); transform: translateY(-2px); }}
                .user-info {{ display: flex; align-items: center; gap: 1rem; color: #fff; }}
                .container {{ max-width: 1200px; margin: 2rem auto; padding: 0 2rem; }}
                .dashboard-header {{
                    text-align: center; margin-bottom: 3rem; padding: 2rem;
                    background: rgba(255,255,255,0.9); border-radius: 20px; border: 2px solid #f44336;
                    box-shadow: 0 10px 30px rgba(244,67,54,0.2);
                }}
                .dashboard-header h1 {{ color: #d32f2f; margin-bottom: 1rem; font-weight: 700; }}
                .team-info {{
                    display: flex; justify-content: center; gap: 3rem; margin-top: 1rem;
                    flex-wrap: wrap;
                }}
                .stat-card {{
                    background: linear-gradient(135deg, #fff, #ffebee); padding: 1rem 2rem; border-radius: 15px;
                    text-align: center; border: 2px solid #f44336; box-shadow: 0 5px 15px rgba(244,67,54,0.2);
                }}
                .stat-card h3 {{ color: #d32f2f; font-size: 2rem; font-weight: 700; }}
                .boxes-grid {{
                    display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
                    gap: 2rem; margin-top: 2rem;
                }}
                .box-item {{
                    background: linear-gradient(135deg, #fff, #ffebee); border: 2px solid #ffcdd2; border-radius: 20px;
                    padding: 1.5rem; transition: all 0.3s ease; box-shadow: 0 5px 15px rgba(244,67,54,0.1);
                }}
                .box-item:hover {{
                    border-color: #f44336; box-shadow: 0 15px 40px rgba(244,67,54,0.2);
                    transform: translateY(-5px);
                }}
                .box-header {{
                    display: flex; justify-content: space-between; align-items: center;
                    margin-bottom: 1rem;
                }}
                .box-os {{ color: #f57c00; font-weight: bold; }}
                .box-difficulty {{
                    color: white; padding: 0.25rem 0.5rem; border-radius: 15px; font-size: 0.8rem;
                }}
                .box-content h4 {{ color: #d32f2f; margin-bottom: 0.5rem; font-weight: 700; }}
                .box-description {{ color: #555; margin-bottom: 1rem; font-size: 0.9rem; }}
                .box-details {{
                    display: flex; justify-content: space-between; align-items: center;
                    margin-bottom: 1rem; font-size: 0.9rem;
                }}
                .box-category {{ color: #28a745; }}
                .box-value {{ color: #ffc107; font-weight: bold; }}
                .flag-form {{ margin-top: 1rem; }}
                .input-group {{
                    display: flex; gap: 0.5rem;
                }}
                .input-group input {{
                    flex: 1; padding: 0.5rem; border: 1px solid #333; border-radius: 4px;
                    background: rgba(0,0,0,0.5); color: #ffffff;
                }}
                .input-group input:focus {{
                    outline: none; border-color: #f44336; box-shadow: 0 0 10px rgba(244,67,54,0.2);
                }}
                .input-group button {{
                    padding: 0.5rem 1rem; background: linear-gradient(45deg, #f44336, #d32f2f); color: #fff; border: none;
                    border-radius: 25px; cursor: pointer; font-weight: bold; transition: all 0.3s ease;
                }}
                .input-group button:hover {{ 
                    background: linear-gradient(45deg, #d32f2f, #b71c1c); 
                    transform: translateY(-2px); box-shadow: 0 5px 15px rgba(244,67,54,0.3);
                }}
                .challenge-files {{ margin: 1rem 0; padding: 1rem; background: rgba(244,67,54,0.1); border-radius: 15px; border: 1px solid #ffcdd2; }}
                .challenge-files h5 {{ color: #d32f2f; margin-bottom: 0.5rem; font-weight: 700; }}
                .file-download {{ margin: 0.5rem 0; }}
                .download-link {{ 
                    color: #ffc107; text-decoration: none; padding: 0.25rem 0.5rem; 
                    border: 1px solid #ffc107; border-radius: 4px; display: inline-block;
                    font-size: 0.9rem;
                }}
                .download-link:hover {{ background: rgba(255,193,7,0.2); }}
                .footer {{
                    text-align: center; padding: 2rem; margin-top: 3rem;
                    border-top: 1px solid #333; color: #666;
                }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="/scoreboard" title="Go to Scoreboard">
                    ← 🏆
                </a>
            </div>
            
            <nav class="navbar">
                <div class="navbar-brand">🚀 Root the Box</div>
                <div class="navbar-nav">
                    <a href="/" class="nav-link">🏠 Boxes</a>
                    <a href="/scoreboard" class="nav-link">🏆 Scoreboard</a>
                    <a href="/teams" class="nav-link">👥 Teams</a>
                </div>
                <div class="user-info">
                    <span>👤 {user_info[1]} ({user_info[5] or 'No Team'})</span>
                    <a href="/logout" class="nav-link">🚪 Logout</a>
                </div>
            </nav>
            
            <div class="container">
                <div class="dashboard-header">
                    <h1>🎯 Capture The Flag Challenges</h1>
                    <p>Welcome to Root the Box - Flag Frenzy Edition</p>
                    <div class="team-info">
                        <div class="stat-card">
                            <h3>8</h3>
                            <p>Available Boxes</p>
                        </div>
                        <div class="stat-card">
                            <h3>${user_info[4] or 0}</h3>
                            <p>Your Score</p>
                        </div>
                        <div class="stat-card">
                            <h3>{user_info[5] or 'None'}</h3>
                            <p>Your Team</p>
                        </div>
                    </div>
                </div>
                
                <div class="boxes-grid">
                    {challenges_html}
                </div>
            </div>
            
            <div class="footer">
                <p>🎯 Root the Box - Flag Frenzy Edition | Real-time CTF Platform</p>
                <p style="margin-top: 1rem; font-size: 0.8rem;">
                    <a href="/admin/login" style="color: #333; text-decoration: none;">🛡️</a>
                </p>
            </div>
            
            <script>
                // Auto-refresh every 60 seconds
                setTimeout(function(){{ window.location.reload(); }}, 60000);
            </script>
        </body>
        </html>
        '''

class RegisterHandler(BaseHandler):
    def get(self):
        self.write(self.render_register())
    
    def post(self):
        username = self.get_argument("username", "").strip()
        email = self.get_argument("email", "").strip()
        password = self.get_argument("password", "").strip()
        confirm_password = self.get_argument("confirm_password", "").strip()
        
        if not all([username, email, password, confirm_password]):
            self.write(self.render_register("❌ All fields are required!"))
            return
        
        if password != confirm_password:
            self.write(self.render_register("❌ Passwords do not match!"))
            return
        
        if len(password) < 6:
            self.write(self.render_register("❌ Password must be at least 6 characters!"))
            return
        
        success, result = db.register_user(username, email, password)
        if success:
            self.set_secure_cookie("user_id", str(result))
            self.set_secure_cookie("username", username)
            self.redirect("/teams")
        else:
            self.write(self.render_register(f"❌ {result}"))
    
    def render_register(self, error=""):
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Register - Root the Box</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
                    color: #ffffff; min-height: 100vh; display: flex; align-items: center; justify-content: center;
                }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(0,212,255,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(0,212,255,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(0,212,255,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(0,212,255,0.5);
                }}
                .back-nav a {{ 
                    color: #000; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
                .register-container {{
                    background: rgba(0,0,0,0.8); padding: 3rem; border-radius: 15px;
                    max-width: 500px; width: 100%; border: 2px solid #00d4ff;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
                }}
                .register-header {{ text-align: center; margin-bottom: 2rem; }}
                .register-header h1 {{ color: #00d4ff; margin-bottom: 0.5rem; }}
                .form-group {{ margin-bottom: 1.5rem; }}
                .form-group label {{ display: block; margin-bottom: 0.5rem; color: #cccccc; }}
                .form-control {{
                    width: 100%; padding: 1rem; border: 1px solid #333; border-radius: 8px;
                    background: rgba(0,0,0,0.5); color: #ffffff; font-size: 1rem;
                }}
                .form-control:focus {{ outline: none; border-color: #00d4ff; }}
                .btn {{
                    width: 100%; padding: 1rem; background: #00d4ff; color: #000; border: none;
                    border-radius: 8px; font-size: 1rem; cursor: pointer; font-weight: bold;
                }}
                .btn:hover {{ background: #0099cc; }}
                .error {{ color: #dc3545; text-align: center; margin-bottom: 1rem; }}
                .login-link {{ text-align: center; margin-top: 1.5rem; }}
                .login-link a {{ color: #00d4ff; text-decoration: none; }}
                .login-link a:hover {{ text-decoration: underline; }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="/login" title="Back to Login">
                    ← 🔐
                </a>
            </div>
            
            <div class="register-container">
                <div class="register-header">
                    <h1>🚀 Join Root the Box</h1>
                    <p>Create your account to start hacking!</p>
                </div>
                
                {f'<div class="error">{error}</div>' if error else ''}
                
                <form method="post">
                    <div class="form-group">
                        <label for="username">Username</label>
                        <input type="text" name="username" id="username" class="form-control" 
                               placeholder="Choose a unique username" required>
                    </div>
                    <div class="form-group">
                        <label for="email">Email Address</label>
                        <input type="email" name="email" id="email" class="form-control" 
                               placeholder="your.email@domain.com" required>
                    </div>
                    <div class="form-group">
                        <label for="password">Password</label>
                        <input type="password" name="password" id="password" class="form-control" 
                               placeholder="Minimum 6 characters" required>
                    </div>
                    <div class="form-group">
                        <label for="confirm_password">Confirm Password</label>
                        <input type="password" name="confirm_password" id="confirm_password" class="form-control" 
                               placeholder="Repeat your password" required>
                    </div>
                    <button type="submit" class="btn">🎯 Create Account</button>
                </form>
                
                <div class="login-link">
                    Already have an account? <a href="/login">Login here</a>
                </div>
            </div>
        </body>
        </html>
        '''

class TeamsHandler(BaseHandler):
    def get(self):
        if not self.current_user:
            self.redirect("/login")
            return
        
        user_info = self.get_current_user_info()
        available_teams = db.get_available_teams()
        self.write(self.render_teams(user_info, available_teams))
    
    def post(self):
        if not self.current_user:
            self.redirect("/login")
            return
        
        action = self.get_argument("action", "")
        user_id = int(self.current_user)
        
        if action == "create":
            team_name = self.get_argument("team_name", "").strip()
            motto = self.get_argument("motto", "Hack the Planet!").strip()
            
            if not team_name:
                self.write(self.render_teams(self.get_current_user_info(), db.get_available_teams(), 
                                           "❌ Team name is required!"))
                return
            
            success, result = db.create_team(team_name, motto, user_id)
            if success:
                self.redirect("/")
            else:
                self.write(self.render_teams(self.get_current_user_info(), db.get_available_teams(), 
                                           f"❌ {result}"))
        
        elif action == "join":
            team_id = int(self.get_argument("team_id"))
            success, message = db.join_team(user_id, team_id)
            if success:
                self.redirect("/")
            else:
                self.write(self.render_teams(self.get_current_user_info(), db.get_available_teams(), 
                                           f"❌ {message}"))
    
    def render_teams(self, user_info, available_teams, error=""):
        if user_info and user_info[3]:  # User already has a team
            return f'''
            <!DOCTYPE html>
            <html>
            <head>
                <title>Teams - Root the Box</title>
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <style>
                    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                    body {{ 
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
                        color: #ffffff; min-height: 100vh;
                    }}
                    .back-nav {{
                        position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                        z-index: 1000; background: rgba(0,212,255,0.9); border-radius: 50px;
                        padding: 15px; cursor: pointer; transition: all 0.3s ease;
                        box-shadow: 0 4px 15px rgba(0,212,255,0.3);
                    }}
                    .back-nav:hover {{ 
                        background: rgba(0,212,255,1); transform: translateY(-50%) scale(1.1);
                        box-shadow: 0 6px 20px rgba(0,212,255,0.5);
                    }}
                    .back-nav a {{ 
                        color: #000; text-decoration: none; font-weight: bold; 
                        display: flex; align-items: center; gap: 5px; font-size: 16px;
                    }}
                    .container {{ max-width: 800px; margin: 2rem auto; padding: 2rem; }}
                    .team-status {{
                        background: rgba(0,0,0,0.8); padding: 3rem; border-radius: 15px;
                        text-align: center; border: 2px solid #28a745;
                    }}
                    .team-status h1 {{ color: #28a745; margin-bottom: 1rem; }}
                    .btn {{ 
                        padding: 1rem 2rem; background: #00d4ff; color: #000; 
                        text-decoration: none; border-radius: 8px; font-weight: bold;
                        display: inline-block; margin-top: 2rem;
                    }}
                    .btn:hover {{ background: #0099cc; }}
                </style>
            </head>
            <body>
                <div class="back-nav">
                    <a href="/" title="Back to Challenges">
                        ← 🎯
                    </a>
                </div>
                
                <div class="container">
                    <div class="team-status">
                        <h1>✅ You're already in a team!</h1>
                        <p>Team: <strong>{user_info[5]}</strong></p>
                        <p>You can now start competing in challenges.</p>
                        <a href="/" class="btn">🎯 Start Hacking</a>
                    </div>
                </div>
            </body>
            </html>
            '''
        
        teams_html = ""
        for team in available_teams:
            teams_html += f'''
            <div class="team-card">
                <div class="team-info">
                    <h3>👥 {team[1]}</h3>
                    <p class="team-motto">"{team[2]}"</p>
                    <p class="team-members">Members: {team[3]}/2</p>
                </div>
                <form method="post" style="display: inline;">
                    <input type="hidden" name="action" value="join">
                    <input type="hidden" name="team_id" value="{team[0]}">
                    <button type="submit" class="btn btn-join">Join Team</button>
                </form>
            </div>
            '''
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Teams - Root the Box</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
                    color: #ffffff; min-height: 100vh;
                }}
                .container {{ max-width: 1000px; margin: 2rem auto; padding: 2rem; }}
                .page-header {{ text-align: center; margin-bottom: 3rem; }}
                .page-header h1 {{ color: #00d4ff; font-size: 2.5rem; margin-bottom: 1rem; }}
                .team-options {{ display: grid; grid-template-columns: 1fr 1fr; gap: 3rem; margin-bottom: 3rem; }}
                .option-card {{
                    background: rgba(0,0,0,0.8); padding: 2rem; border-radius: 15px;
                    border: 2px solid #00d4ff;
                }}
                .option-card h2 {{ color: #00d4ff; margin-bottom: 1rem; }}
                .form-group {{ margin-bottom: 1.5rem; }}
                .form-group label {{ display: block; margin-bottom: 0.5rem; color: #cccccc; }}
                .form-control {{
                    width: 100%; padding: 1rem; border: 1px solid #333; border-radius: 8px;
                    background: rgba(0,0,0,0.5); color: #ffffff;
                }}
                .form-control:focus {{ outline: none; border-color: #00d4ff; }}
                .btn {{
                    padding: 1rem 2rem; border: none; border-radius: 8px; cursor: pointer;
                    font-weight: bold; text-decoration: none; display: inline-block;
                }}
                .btn-primary {{ background: #00d4ff; color: #000; }}
                .btn-primary:hover {{ background: #0099cc; }}
                .btn-join {{ background: #28a745; color: #fff; }}
                .btn-join:hover {{ background: #218838; }}
                .available-teams {{ margin-top: 2rem; }}
                .teams-grid {{ display: grid; gap: 1rem; }}
                .team-card {{
                    background: rgba(0,0,0,0.6); padding: 1.5rem; border-radius: 10px;
                    border: 1px solid #333; display: flex; justify-content: space-between; align-items: center;
                }}
                .team-info h3 {{ color: #00d4ff; margin-bottom: 0.5rem; }}
                .team-motto {{ color: #ffc107; font-style: italic; }}
                .team-members {{ color: #28a745; margin-top: 0.5rem; }}
                .error {{ color: #dc3545; text-align: center; margin-bottom: 2rem; }}
                .note {{ 
                    background: rgba(255,193,7,0.1); border: 1px solid #ffc107; 
                    padding: 1rem; border-radius: 8px; color: #ffc107; text-align: center;
                }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="/login" title="Back to Login">
                    ← 🔐
                </a>
            </div>
            
            <div class="container">
                <div class="page-header">
                    <h1>👥 Team Management</h1>
                    <p>You need to join or create a team to participate in challenges</p>
                </div>
                
                <div class="note">
                    <strong>⚠️ Important:</strong> Teams can have a maximum of 2 members only!
                </div>
                
                {f'<div class="error">{error}</div>' if error else ''}
                
                <div class="team-options">
                    <div class="option-card">
                        <h2>🆕 Create New Team</h2>
                        <form method="post">
                            <input type="hidden" name="action" value="create">
                            <div class="form-group">
                                <label for="team_name">Team Name</label>
                                <input type="text" name="team_name" id="team_name" class="form-control" 
                                       placeholder="Enter team name" required>
                            </div>
                            <div class="form-group">
                                <label for="motto">Team Motto</label>
                                <input type="text" name="motto" id="motto" class="form-control" 
                                       placeholder="Hack the Planet!" value="Hack the Planet!">
                            </div>
                            <button type="submit" class="btn btn-primary">Create Team</button>
                        </form>
                    </div>
                    
                    <div class="option-card">
                        <h2>🤝 Join Existing Team</h2>
                        <p>Choose from available teams that need members:</p>
                        
                        <div class="available-teams">
                            <div class="teams-grid">
                                {teams_html if teams_html else '<p style="color: #666; text-align: center;">No teams available for joining</p>'}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </body>
        </html>
        '''

class LoginHandler(BaseHandler):
    def get(self):
        if self.current_user:
            self.redirect("/")
            return
        self.write(self.render_login())
    
    def post(self):
        username = self.get_argument("username")
        password = self.get_argument("password")
        
        user = db.authenticate_user(username, password)
        if user:
            self.set_secure_cookie("user_id", str(user[0]))
            self.set_secure_cookie("username", user[1])
            self.redirect("/")
        else:
            self.write(self.render_login("❌ Invalid username or password!"))
    
    def render_login(self, error=""):
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Login - Root the Box</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 25%, #ef9a9a 75%, #e57373 100%);
                    color: #1a0000; min-height: 100vh; display: flex; align-items: center; justify-content: center;
                }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(244,67,54,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(244,67,54,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(244,67,54,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(244,67,54,0.5);
                }}
                .back-nav a {{ 
                    color: #fff; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
                .login-container {{
                    background: rgba(255,255,255,0.95); padding: 3rem; border-radius: 25px;
                    max-width: 450px; width: 100%; border: 3px solid #f44336;
                    box-shadow: 0 20px 60px rgba(244,67,54,0.2);
                }}
                .login-header {{ text-align: center; margin-bottom: 2rem; }}
                .login-header h1 {{ color: #d32f2f; margin-bottom: 0.5rem; font-weight: 700; }}
                .form-group {{ margin-bottom: 1.5rem; }}
                .form-control {{
                    width: 100%; padding: 1rem; border: 2px solid #ffcdd2; border-radius: 15px;
                    background: rgba(255,255,255,0.8); color: #1a0000; font-size: 1rem;
                }}
                .form-control:focus {{ outline: none; border-color: #f44336; box-shadow: 0 0 15px rgba(244,67,54,0.2); }}
                .btn {{
                    width: 100%; padding: 1rem; background: linear-gradient(45deg, #f44336, #d32f2f); color: #fff; border: none;
                    border-radius: 25px; font-size: 1rem; cursor: pointer; font-weight: bold; transition: all 0.3s ease;
                }}
                .btn:hover {{ 
                    background: linear-gradient(45deg, #d32f2f, #b71c1c); 
                    transform: translateY(-2px); box-shadow: 0 8px 25px rgba(244,67,54,0.4);
                }}
                .error {{ color: #d32f2f; text-align: center; margin-bottom: 1rem; font-weight: 600; }}
                .demo-creds {{
                    background: rgba(244,67,54,0.1); padding: 1rem; border-radius: 15px; 
                    margin-top: 1rem; font-size: 0.9rem; border: 1px solid #ffcdd2;
                }}
                .register-link {{ text-align: center; margin-top: 1.5rem; }}
                .register-link a {{ color: #d32f2f; text-decoration: none; font-weight: 600; }}
                .register-link a:hover {{ text-decoration: underline; }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="javascript:history.back()" title="Go Back">
                    ← ↩️
                </a>
            </div>
            
            <div class="login-container">
                <div class="login-header">
                    <h1>🚀 Root the Box</h1>
                    <h2>Flag Frenzy CTF</h2>
                    <p>Enter your credentials to start hacking</p>
                </div>
                
                {f'<div class="error">{error}</div>' if error else ''}
                
                <form method="post">
                    <div class="form-group">
                        <input type="text" name="username" class="form-control" 
                               placeholder="Username" required autofocus>
                    </div>
                    <div class="form-group">
                        <input type="password" name="password" class="form-control" 
                               placeholder="Password" required>
                    </div>
                    <button type="submit" class="btn">🔐 Login</button>
                </form>
                
                <div class="demo-creds">
                    <strong>🎯 Demo Credentials:</strong><br>
                    Admin: <code>admin</code> / <code>rootthebox</code>
                </div>
                
                <div class="register-link">
                    New here? <a href="/register">Create an account</a>
                </div>
            </div>
        </body>
        </html>
        '''

class SubmitHandler(BaseHandler):
    def post(self, challenge_id):
        if not self.current_user:
            self.redirect("/login")
            return
        
        submitted_flag = self.get_argument("flag")
        success, points = db.submit_flag(int(self.current_user), int(challenge_id), submitted_flag)
        
        if success:
            self.write(f'''
            <html>
            <head>
                <title>Flag Submitted</title>
                <style>
                    body {{ 
                        font-family: Arial; text-align: center; padding: 50px; 
                        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
                        color: white; min-height: 100vh; display: flex; align-items: center; justify-content: center;
                    }}
                    .result {{ background: rgba(0,0,0,0.8); padding: 3rem; border-radius: 15px; border: 2px solid #28a745; }}
                    .btn {{ background: #28a745; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold; }}
                </style>
            </head>
            <body>
                <div class="result">
                    <h1>🎉 Correct Flag!</h1>
                    <p>Congratulations! You earned <strong>${points} points</strong>!</p>
                    <p>Keep going and capture more flags!</p>
                    <a href="/" class="btn">Continue Hacking</a>
                </div>
            </body>
            </html>
            ''')
        else:
            self.write(f'''
            <html>
            <head>
                <title>Flag Incorrect</title>
                <style>
                    body {{ 
                        font-family: Arial; text-align: center; padding: 50px; 
                        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
                        color: white; min-height: 100vh; display: flex; align-items: center; justify-content: center;
                    }}
                    .result {{ background: rgba(0,0,0,0.8); padding: 3rem; border-radius: 15px; border: 2px solid #dc3545; }}
                    .btn {{ background: #dc3545; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; font-weight: bold; }}
                </style>
            </head>
            <body>
                <div class="result">
                    <h1>❌ Incorrect Flag</h1>
                    <p>That's not the right flag. Keep trying!</p>
                    <p>Double-check your analysis and try again.</p>
                    <a href="/" class="btn">Try Again</a>
                </div>
            </body>
            </html>
            ''')

class ScoreboardHandler(BaseHandler):
    def get(self):
        scoreboard = db.get_scoreboard()
        stats = db.get_competition_stats() if db.is_competition_active() else None
        self.write(self.render_scoreboard(scoreboard, stats))
    
    def render_scoreboard(self, scoreboard, stats=None):
        rows = ""
        for i, (team_name, score, flags, members) in enumerate(scoreboard, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"#{i}"
            row_class = "first-place" if i == 1 else "second-place" if i == 2 else "third-place" if i == 3 else ""
            
            rows += f'''
            <tr class="{row_class}">
                <td class="rank">{medal}</td>
                <td class="team-name">{team_name or 'Unknown Team'}</td>
                <td class="members">{members or 'No members'}</td>
                <td class="score">${score or 0}</td>
                <td class="flags">{flags or 0}</td>
            </tr>
            '''
        
        # Generate statistics HTML if competition is active
        stats_html = ""
        if stats:
            # Category stats
            category_html = ""
            for category, completions in stats['categories']:
                category_html += f'<div class="stat-item"><span>{category}</span><span>{completions} solves</span></div>'
            
            # Difficulty stats
            difficulty_html = ""
            difficulty_names = {1: "Easy ⭐", 2: "Medium ⭐⭐", 3: "Hard ⭐⭐⭐"}
            for difficulty, completions in stats['difficulties']:
                diff_name = difficulty_names.get(difficulty, f"Level {difficulty}")
                difficulty_html += f'<div class="stat-item"><span>{diff_name}</span><span>{completions} solves</span></div>'
            
            stats_html = f'''
            <div class="competition-stats">
                <h2>📊 Live Competition Statistics</h2>
                <div class="stats-grid">
                    <div class="stat-section">
                        <h3>🎯 Challenge Categories</h3>
                        <div class="stat-list">
                            {category_html}
                        </div>
                    </div>
                    <div class="stat-section">
                        <h3>⭐ Difficulty Breakdown</h3>
                        <div class="stat-list">
                            {difficulty_html}
                        </div>
                    </div>
                </div>
            </div>
            '''
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Scoreboard - Root the Box</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
                    color: #ffffff; min-height: 100vh;
                }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(0,212,255,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(0,212,255,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(0,212,255,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(0,212,255,0.5);
                }}
                .back-nav a {{ 
                    color: #000; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
                .navbar {{
                    background: rgba(0,0,0,0.9); padding: 1rem 2rem; 
                    display: flex; justify-content: space-between; align-items: center;
                    border-bottom: 2px solid #00d4ff;
                }}
                .navbar-brand {{ font-size: 1.5rem; font-weight: bold; color: #00d4ff; }}
                .navbar-nav {{ display: flex; gap: 2rem; }}
                .nav-link {{ color: #ffffff; text-decoration: none; padding: 0.5rem 1rem; border-radius: 4px; }}
                .nav-link:hover {{ background: rgba(0,212,255,0.2); }}
                .container {{ max-width: 1000px; margin: 2rem auto; padding: 0 2rem; }}
                .scoreboard-header {{ text-align: center; margin-bottom: 3rem; }}
                .scoreboard-header h1 {{ color: #00d4ff; font-size: 2.5rem; margin-bottom: 1rem; }}
                .scoreboard-table {{
                    background: rgba(0,0,0,0.8); border-radius: 15px; overflow: hidden;
                    border: 2px solid #00d4ff;
                }}
                table {{ width: 100%; border-collapse: collapse; }}
                th {{ 
                    background: #00d4ff; color: #000; padding: 1rem; text-align: left; 
                    font-weight: bold; font-size: 1.1rem;
                }}
                td {{ padding: 1rem; border-bottom: 1px solid #333; }}
                tr:hover {{ background: rgba(0,212,255,0.1); }}
                .first-place {{ background: rgba(255,215,0,0.1); }}
                .second-place {{ background: rgba(192,192,192,0.1); }}
                .third-place {{ background: rgba(205,127,50,0.1); }}
                .rank {{ font-size: 1.2rem; font-weight: bold; }}
                .team-name {{ color: #00d4ff; font-weight: bold; }}
                .score {{ color: #ffc107; font-weight: bold; font-size: 1.1rem; }}
                .flags {{ color: #28a745; font-weight: bold; }}
                .members {{ color: #cccccc; font-size: 0.9rem; }}
                .refresh-note {{ 
                    text-align: center; margin-top: 2rem; color: #666; 
                    background: rgba(0,0,0,0.5); padding: 1rem; border-radius: 8px;
                }}
                .competition-stats {{
                    background: rgba(0,0,0,0.8); padding: 2rem; border-radius: 15px;
                    margin-bottom: 2rem; border: 1px solid #00d4ff;
                }}
                .competition-stats h2 {{ color: #00d4ff; text-align: center; margin-bottom: 1.5rem; }}
                .stats-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; }}
                .stat-section {{ background: rgba(0,212,255,0.1); padding: 1.5rem; border-radius: 10px; }}
                .stat-section h3 {{ color: #00d4ff; margin-bottom: 1rem; }}
                .stat-list {{ display: flex; flex-direction: column; gap: 0.5rem; }}
                .stat-item {{ 
                    display: flex; justify-content: space-between; padding: 0.5rem; 
                    background: rgba(0,0,0,0.3); border-radius: 5px;
                }}
                .stat-item span:first-child {{ color: #ffffff; }}
                .stat-item span:last-child {{ color: #ffc107; font-weight: bold; }}
            </style>
            <script>
                setTimeout(function(){{ window.location.reload(); }}, 30000); // Auto-refresh every 30 seconds
            </script>
        </head>
        <body>
            <div class="back-nav">
                <a href="/" title="Back to Challenges">
                    ← 🎯
                </a>
            </div>
            
            <nav class="navbar">
                <div class="navbar-brand">🚀 Root the Box</div>
                <div class="navbar-nav">
                    <a href="/" class="nav-link">🏠 Boxes</a>
                    <a href="/scoreboard" class="nav-link">🏆 Scoreboard</a>
                    <a href="/teams" class="nav-link">👥 Teams</a>
                </div>
            </nav>
            
            <div class="container">
                <div class="scoreboard-header">
                    <h1>🏆 Live Team Scoreboard</h1>
                    <p>Real-time rankings • Updated every 30 seconds</p>
                </div>
                
                {stats_html}
                
                <div class="scoreboard-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Rank</th>
                                <th>Team Name</th>
                                <th>Members</th>
                                <th>Score</th>
                                <th>Flags</th>
                            </tr>
                        </thead>
                        <tbody>
                            {rows if rows else '<tr><td colspan="5" style="text-align: center; color: #666;">No teams registered yet</td></tr>'}
                        </tbody>
                    </table>
                </div>
                
                <div class="refresh-note">
                    <p>🔄 Scoreboard automatically refreshes every 30 seconds</p>
                    <p>💡 Teams can have a maximum of 2 members</p>
                </div>
            </div>
        </body>
        </html>
        '''

class LogoutHandler(BaseHandler):
    def get(self):
        self.clear_cookie("user_id")
        self.clear_cookie("username")
        self.redirect("/login")

class AdminLoginHandler(BaseHandler):
    def get(self):
        # Check if already logged in as admin
        admin_token = self.get_secure_cookie("admin_session")
        if admin_token:
            client_ip = self.request.remote_ip
            session_data = db.validate_admin_session(admin_token.decode('utf-8'), client_ip)
            if session_data:
                self.redirect("/admin/dashboard")
                return
        
        self.write(self.render_admin_login())
    
    def post(self):
        username = self.get_argument("username", "").strip()
        password = self.get_argument("password", "").strip()
        
        # Enhanced security checks
        client_ip = self.request.remote_ip
        user_agent = self.request.headers.get("User-Agent", "Unknown")
        
        if not username or not password:
            self.write(self.render_admin_login("❌ Username and password required!"))
            return
        
        # Authenticate admin user
        user = db.authenticate_admin(username, password)
        if not user:  # Check if user exists and is admin
            # Log failed attempt
            try:
                db.log_admin_action(0, "FAILED_LOGIN", f"Failed admin login attempt: {username}", client_ip)
            except:
                pass  # Don't fail if logging fails
            self.write(self.render_admin_login("❌ Invalid admin credentials or insufficient privileges!"))
            return
        
        # Create secure admin session
        session_token = db.create_admin_session(user[0], client_ip, user_agent)
        self.set_secure_cookie("admin_session", session_token, expires_days=1)
        
        # Log successful login
        db.log_admin_action(user[0], "LOGIN", "Admin login successful", client_ip)
        
        self.redirect("/admin/dashboard")
    
    def render_admin_login(self, error=""):
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Admin Login - Root the Box</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #000000 0%, #1a1a2e 50%, #16213e 100%);
                    color: #ffffff; min-height: 100vh; display: flex; align-items: center; justify-content: center;
                }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(255,107,53,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(255,107,53,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(255,107,53,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(255,107,53,0.5);
                }}
                .back-nav a {{ 
                    color: #000; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
                .admin-login-container {{
                    background: rgba(0,0,0,0.9); padding: 3rem; border-radius: 15px;
                    max-width: 450px; width: 100%; border: 2px solid #ff6b35;
                    box-shadow: 0 10px 30px rgba(255,107,53,0.3);
                }}
                .admin-header {{ text-align: center; margin-bottom: 2rem; }}
                .admin-header h1 {{ color: #ff6b35; margin-bottom: 0.5rem; }}
                .admin-header .shield {{ font-size: 3rem; margin-bottom: 1rem; }}
                .security-notice {{
                    background: rgba(255,107,53,0.1); border: 1px solid #ff6b35;
                    padding: 1rem; border-radius: 8px; margin-bottom: 2rem; font-size: 0.9rem;
                    text-align: center;
                }}
                .form-group {{ margin-bottom: 1.5rem; }}
                .form-control {{
                    width: 100%; padding: 1rem; border: 1px solid #333; border-radius: 8px;
                    background: rgba(0,0,0,0.7); color: #ffffff; font-size: 1rem;
                }}
                .form-control:focus {{ outline: none; border-color: #ff6b35; }}
                .btn-admin {{
                    width: 100%; padding: 1rem; background: #ff6b35; color: #000; border: none;
                    border-radius: 8px; font-size: 1rem; cursor: pointer; font-weight: bold;
                }}
                .btn-admin:hover {{ background: #e55a2b; }}
                .error {{ color: #dc3545; text-align: center; margin-bottom: 1rem; }}
                .back-link {{ text-align: center; margin-top: 1.5rem; }}
                .back-link a {{ color: #ff6b35; text-decoration: none; }}
                .back-link a:hover {{ text-decoration: underline; }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="/" title="Back to Main Site">
                    ← 🏠
                </a>
            </div>
            
            <div class="admin-login-container">
                <div class="admin-header">
                    <div class="shield">🛡️</div>
                    <h1>Admin Access</h1>
                    <h2>Root the Box Control Panel</h2>
                </div>
                
                <div class="security-notice">
                    <strong>🔒 Secure Admin Area</strong><br>
                    This area is restricted to authorized administrators only.
                    All access attempts are logged and monitored.
                </div>
                
                {f'<div class="error">{error}</div>' if error else ''}
                
                <form method="post">
                    <div class="form-group">
                        <input type="text" name="username" class="form-control" 
                               placeholder="Admin Username" required autofocus>
                    </div>
                    <div class="form-group">
                        <input type="password" name="password" class="form-control" 
                               placeholder="Admin Password" required>
                    </div>
                    <button type="submit" class="btn-admin">🔐 Secure Login</button>
                </form>
                
                <div class="back-link">
                    <a href="/">← Back to Main Site</a>
                </div>
            </div>
        </body>
        </html>
        '''

class AdminDashboardHandler(BaseHandler):
    @admin_required
    def get(self):
        stats = db.get_admin_stats()
        self.write(self.render_admin_dashboard(stats))
    
    def render_admin_dashboard(self, stats):
        recent_activity_html = ""
        for activity in stats['recent_activity']:
            recent_activity_html += f'''
            <tr>
                <td>{activity[0]}</td>
                <td>{activity[2]}</td>
                <td>{activity[1]}</td>
            </tr>
            '''
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Admin Dashboard - Root the Box</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #000000 0%, #1a1a2e 50%, #16213e 100%);
                    color: #ffffff; min-height: 100vh;
                }}
                .admin-navbar {{
                    background: rgba(0,0,0,0.95); padding: 1rem 2rem; 
                    display: flex; justify-content: space-between; align-items: center;
                    border-bottom: 2px solid #ff6b35;
                }}
                .admin-brand {{ font-size: 1.5rem; font-weight: bold; color: #ff6b35; }}
                .admin-nav {{ display: flex; gap: 2rem; }}
                .admin-nav-link {{ color: #ffffff; text-decoration: none; padding: 0.5rem 1rem; border-radius: 4px; }}
                .admin-nav-link:hover {{ background: rgba(255,107,53,0.2); }}
                .admin-user {{ display: flex; align-items: center; gap: 1rem; }}
                .container {{ max-width: 1200px; margin: 2rem auto; padding: 0 2rem; }}
                .dashboard-header {{ text-align: center; margin-bottom: 3rem; }}
                .dashboard-header h1 {{ color: #ff6b35; font-size: 2.5rem; margin-bottom: 1rem; }}
                .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 2rem; margin-bottom: 3rem; }}
                .stat-card {{
                    background: rgba(0,0,0,0.8); padding: 2rem; border-radius: 15px;
                    border: 2px solid #ff6b35; text-align: center;
                }}
                .stat-card h3 {{ color: #ff6b35; font-size: 2.5rem; margin-bottom: 0.5rem; }}
                .stat-card p {{ color: #cccccc; }}
                .admin-section {{
                    background: rgba(0,0,0,0.8); padding: 2rem; border-radius: 15px;
                    border: 1px solid #333; margin-bottom: 2rem;
                }}
                .admin-section h2 {{ color: #ff6b35; margin-bottom: 1.5rem; }}
                .action-buttons {{ display: flex; gap: 1rem; flex-wrap: wrap; }}
                .btn-admin {{
                    padding: 1rem 2rem; border: none; border-radius: 8px; cursor: pointer;
                    font-weight: bold; text-decoration: none; display: inline-block;
                }}
                .btn-primary {{ background: #ff6b35; color: #000; }}
                .btn-primary:hover {{ background: #e55a2b; }}
                .btn-success {{ background: #28a745; color: #fff; }}
                .btn-success:hover {{ background: #218838; }}
                .btn-danger {{ background: #dc3545; color: #fff; }}
                .btn-danger:hover {{ background: #c82333; }}
                .activity-table {{ width: 100%; border-collapse: collapse; }}
                .activity-table th {{ background: #ff6b35; color: #000; padding: 1rem; text-align: left; }}
                .activity-table td {{ padding: 0.75rem; border-bottom: 1px solid #333; }}
                .activity-table tr:hover {{ background: rgba(255,107,53,0.1); }}
                .security-status {{
                    background: rgba(40,167,69,0.1); border: 1px solid #28a745;
                    padding: 1rem; border-radius: 8px; color: #28a745; text-align: center;
                }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(255,107,53,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(255,107,53,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(255,107,53,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(255,107,53,0.5);
                }}
                .back-nav a {{ 
                    color: #000; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="/" title="Back to Main Dashboard">
                    ← 🏠
                </a>
            </div>
            
            <nav class="admin-navbar">
                <div class="admin-brand">🛡️ Admin Control Panel</div>
                <div class="admin-nav">
                    <a href="/admin/dashboard" class="admin-nav-link">📊 Dashboard</a>
                    <a href="/admin/challenges" class="admin-nav-link">🎯 Challenges</a>
                    <a href="/admin/users" class="admin-nav-link">👥 Users</a>
                    <a href="/admin/logs" class="admin-nav-link">📋 Activity Logs</a>
                </div>
                <div class="admin-user">
                    <span>👤 {self.admin_user['username']}</span>
                    <a href="/admin/logout" class="admin-nav-link">🚪 Logout</a>
                </div>
            </nav>
            
            <div class="container">
                <div class="dashboard-header">
                    <h1>🎯 Root the Box Admin Dashboard</h1>
                    <p>Central Management & Control Center</p>
                </div>
                
                <div class="security-status">
                    <strong>🔒 System Status:</strong> Secure • Session Active • All Systems Operational
                </div>
                
                <div class="stats-grid">
                    <div class="stat-card">
                        <h3>{stats['users']}</h3>
                        <p>👤 Registered Users</p>
                    </div>
                    <div class="stat-card">
                        <h3>{stats['teams']}</h3>
                        <p>👥 Active Teams</p>
                    </div>
                    <div class="stat-card">
                        <h3>{stats['challenges']}</h3>
                        <p>🎯 Total Challenges</p>
                    </div>
                    <div class="stat-card">
                        <h3>{stats['captures']}</h3>
                        <p>🏁 Flags Captured</p>
                    </div>
                </div>
                
                <div class="admin-section">
                    <h2>🎯 Challenge Management</h2>
                    <div class="action-buttons">
                        <a href="/admin/challenges/add" class="btn-admin btn-success">➕ Add New Challenge</a>
                        <a href="/admin/challenges" class="btn-admin btn-primary">📋 Manage Challenges</a>
                        <a href="/admin/challenges/import" class="btn-admin btn-primary">📤 Import Challenges</a>
                    </div>
                </div>
                
                <div class="admin-section">
                    <h2>👥 User & Team Management</h2>
                    <div class="action-buttons">
                        <a href="/admin/users" class="btn-admin btn-primary">👤 Manage Users</a>
                        <a href="/admin/teams" class="btn-admin btn-primary">👥 Manage Teams</a>
                        <a href="/admin/logs" class="btn-admin btn-primary">� Activity Logs</a>
                    </div>
                </div>
                
                <div class="admin-section">
                    <h2>📊 Recent Activity</h2>
                    <table class="activity-table">
                        <thead>
                            <tr>
                                <th>User</th>
                                <th>Challenge</th>
                                <th>Timestamp</th>
                            </tr>
                        </thead>
                        <tbody>
                            {recent_activity_html if recent_activity_html else '<tr><td colspan="3" style="text-align: center; color: #666;">No recent activity</td></tr>'}
                        </tbody>
                    </table>
                </div>
            </div>
            
            <script>
                // Auto-refresh dashboard every 60 seconds
                setTimeout(function(){{ window.location.reload(); }}, 60000);
            </script>
        </body>
        </html>
        '''

class AdminChallengesHandler(BaseHandler):
    @admin_required
    def get(self):
        challenges = db.get_challenges()
        self.write(self.render_admin_challenges(challenges))
    
    def render_admin_challenges(self, challenges):
        challenges_html = ""
        for challenge in challenges:
            difficulty_stars = "⭐" * challenge[4]
            challenges_html += f'''
            <tr>
                <td>{challenge[0]}</td>
                <td><strong>{challenge[1]}</strong></td>
                <td>{challenge[6]}</td>
                <td>{difficulty_stars}</td>
                <td>${challenge[5]}</td>
                <td>
                    <a href="/admin/challenges/edit/{challenge[0]}" class="btn-small btn-primary">✏️ Edit</a>
                    <a href="/admin/challenges/delete/{challenge[0]}" class="btn-small btn-danger" 
                       onclick="return confirm('Are you sure you want to delete this challenge?')">🗑️ Delete</a>
                </td>
            </tr>
            '''
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Challenge Management - Admin Panel</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #000000 0%, #1a1a2e 50%, #16213e 100%);
                    color: #ffffff; min-height: 100vh;
                }}
                .admin-navbar {{
                    background: rgba(0,0,0,0.95); padding: 1rem 2rem; 
                    display: flex; justify-content: space-between; align-items: center;
                    border-bottom: 2px solid #ff6b35;
                }}
                .admin-brand {{ font-size: 1.5rem; font-weight: bold; color: #ff6b35; }}
                .admin-nav {{ display: flex; gap: 2rem; }}
                .admin-nav-link {{ color: #ffffff; text-decoration: none; padding: 0.5rem 1rem; border-radius: 4px; }}
                .admin-nav-link:hover {{ background: rgba(255,107,53,0.2); }}
                .admin-user {{ display: flex; align-items: center; gap: 1rem; }}
                .container {{ max-width: 1200px; margin: 2rem auto; padding: 0 2rem; }}
                .page-header {{ text-align: center; margin-bottom: 3rem; }}
                .page-header h1 {{ color: #ff6b35; font-size: 2.5rem; margin-bottom: 1rem; }}
                .challenges-table {{ width: 100%; border-collapse: collapse; background: rgba(0,0,0,0.8); border-radius: 15px; overflow: hidden; }}
                .challenges-table th {{ background: #ff6b35; color: #000; padding: 1rem; text-align: left; font-weight: bold; }}
                .challenges-table td {{ padding: 1rem; border-bottom: 1px solid #333; }}
                .challenges-table tr:hover {{ background: rgba(255,107,53,0.1); }}
                .btn-small {{ padding: 0.5rem 1rem; margin: 0 0.25rem; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; font-size: 0.9rem; display: inline-block; }}
                .btn-primary {{ background: #ff6b35; color: #000; }}
                .btn-danger {{ background: #dc3545; color: #fff; }}
                .btn-success {{ background: #28a745; color: #fff; }}
                .action-bar {{ margin-bottom: 2rem; text-align: center; }}
                .btn-admin {{ padding: 1rem 2rem; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; text-decoration: none; display: inline-block; }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(255,107,53,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(255,107,53,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(255,107,53,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(255,107,53,0.5);
                }}
                .back-nav a {{ 
                    color: #000; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="/admin/dashboard" title="Back to Admin Dashboard">
                    ← 📊
                </a>
            </div>
            
            <nav class="admin-navbar">
                <div class="admin-brand">🛡️ Admin Control Panel</div>
                <div class="admin-nav">
                    <a href="/admin/dashboard" class="admin-nav-link">📊 Dashboard</a>
                    <a href="/admin/challenges" class="admin-nav-link">🎯 Challenges</a>
                    <a href="/admin/users" class="admin-nav-link">👥 Users</a>
                    <a href="/admin/logs" class="admin-nav-link">📋 Activity Logs</a>
                </div>
                <div class="admin-user">
                    <span>👤 {self.admin_user['username']}</span>
                    <a href="/admin/logout" class="admin-nav-link">🚪 Logout</a>
                </div>
            </nav>
            
            <div class="container">
                <div class="page-header">
                    <h1>🎯 Challenge Management</h1>
                    <p>Create, edit, and manage CTF challenges</p>
                </div>
                
                <div class="action-bar">
                    <a href="/admin/challenges/add" class="btn-admin btn-success">➕ Add New Challenge</a>
                </div>
                
                <table class="challenges-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Category</th>
                            <th>Difficulty</th>
                            <th>Points</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {challenges_html}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        '''

class AdminAddChallengeHandler(BaseHandler):
    @admin_required
    def get(self):
        self.write(self.render_add_challenge())
    
    def post(self):
        name = self.get_argument("name", "").strip()
        description = self.get_argument("description", "").strip()
        category = self.get_argument("category", "").strip()
        difficulty = int(self.get_argument("difficulty", "1"))
        flag = self.get_argument("flag", "").strip()
        value = int(self.get_argument("value", "100"))
        
        if not all([name, description, category, flag]):
            self.write(self.render_add_challenge("❌ All fields are required!"))
            return
        
        # Handle file uploads
        uploaded_files = []
        if 'challenge_files' in self.request.files:
            for file_info in self.request.files['challenge_files']:
                if file_info.filename:
                    # Generate unique filename
                    file_ext = os.path.splitext(file_info.filename)[1]
                    unique_filename = f"{uuid.uuid4().hex}{file_ext}"
                    file_path = os.path.join("uploads", unique_filename)
                    
                    # Save file
                    with open(file_path, 'wb') as f:
                        f.write(file_info.body)
                    
                    uploaded_files.append({
                        'filename': unique_filename,
                        'original_filename': file_info.filename,
                        'file_size': len(file_info.body),
                        'file_type': file_info.content_type or mimetypes.guess_type(file_info.filename)[0]
                    })
        
        success, result = db.add_challenge(name, description, category, difficulty, flag, value, files=uploaded_files)
        if success:
            # Log admin action
            file_count = len(uploaded_files)
            db.log_admin_action(self.admin_user['id'], "ADD_CHALLENGE", 
                              f"Added challenge: {name} ({category}) with {file_count} files", self.request.remote_ip)
            self.redirect("/admin/challenges")
        else:
            # Clean up uploaded files if challenge creation failed
            for file_info in uploaded_files:
                try:
                    os.remove(os.path.join("uploads", file_info['filename']))
                except:
                    pass
            self.write(self.render_add_challenge(f"❌ {result}"))
    
    def render_add_challenge(self, error=""):
        categories = ["Network traffic analysis", "Forensics", "Web Exploitation", "Reverse Engineering", "General skills"]
        category_options = ""
        for cat in categories:
            category_options += f'<option value="{cat}">{cat}</option>'
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Add Challenge - Admin Panel</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #000000 0%, #1a1a2e 50%, #16213e 100%);
                    color: #ffffff; min-height: 100vh;
                }}
                .admin-navbar {{
                    background: rgba(0,0,0,0.95); padding: 1rem 2rem; 
                    display: flex; justify-content: space-between; align-items: center;
                    border-bottom: 2px solid #ff6b35;
                }}
                .admin-brand {{ font-size: 1.5rem; font-weight: bold; color: #ff6b35; }}
                .admin-nav {{ display: flex; gap: 2rem; }}
                .admin-nav-link {{ color: #ffffff; text-decoration: none; padding: 0.5rem 1rem; border-radius: 4px; }}
                .admin-nav-link:hover {{ background: rgba(255,107,53,0.2); }}
                .admin-user {{ display: flex; align-items: center; gap: 1rem; }}
                .container {{ max-width: 800px; margin: 2rem auto; padding: 0 2rem; }}
                .form-container {{ background: rgba(0,0,0,0.8); padding: 3rem; border-radius: 15px; border: 2px solid #ff6b35; }}
                .form-header {{ text-align: center; margin-bottom: 2rem; }}
                .form-header h1 {{ color: #ff6b35; margin-bottom: 1rem; }}
                .form-group {{ margin-bottom: 1.5rem; }}
                .form-group label {{ display: block; margin-bottom: 0.5rem; color: #cccccc; font-weight: bold; }}
                .form-control {{ width: 100%; padding: 1rem; border: 1px solid #333; border-radius: 8px; background: rgba(0,0,0,0.5); color: #ffffff; }}
                .form-control:focus {{ outline: none; border-color: #ff6b35; }}
                textarea.form-control {{ min-height: 120px; resize: vertical; }}
                .btn-admin {{ padding: 1rem 2rem; border: none; border-radius: 8px; cursor: pointer; font-weight: bold; text-decoration: none; }}
                .btn-success {{ background: #28a745; color: #fff; }}
                .btn-success:hover {{ background: #218838; }}
                .btn-secondary {{ background: #6c757d; color: #fff; margin-left: 1rem; }}
                .btn-secondary:hover {{ background: #5a6268; }}
                .error {{ color: #dc3545; text-align: center; margin-bottom: 1rem; }}
                .form-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(255,107,53,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(255,107,53,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(255,107,53,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(255,107,53,0.5);
                }}
                .back-nav a {{ 
                    color: #000; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="/admin/challenges" title="Back to Challenges">
                    ← 🎯
                </a>
            </div>
            
            <nav class="admin-navbar">
                <div class="admin-brand">🛡️ Admin Control Panel</div>
                <div class="admin-nav">
                    <a href="/admin/dashboard" class="admin-nav-link">📊 Dashboard</a>
                    <a href="/admin/challenges" class="admin-nav-link">🎯 Challenges</a>
                    <a href="/admin/users" class="admin-nav-link">👥 Users</a>
                    <a href="/admin/logs" class="admin-nav-link">📋 Activity Logs</a>
                </div>
                <div class="admin-user">
                    <span>👤 {self.admin_user['username']}</span>
                    <a href="/admin/logout" class="admin-nav-link">🚪 Logout</a>
                </div>
            </nav>
            
            <div class="container">
                <div class="form-container">
                    <div class="form-header">
                        <h1>➕ Add New Challenge</h1>
                        <p>Create a new CTF challenge for participants</p>
                    </div>
                    
                    {f'<div class="error">{error}</div>' if error else ''}
                    
                    <form method="post" enctype="multipart/form-data">
                        <div class="form-group">
                            <label for="name">Challenge Name</label>
                            <input type="text" name="name" id="name" class="form-control" 
                                   placeholder="Enter challenge name" required>
                        </div>
                        
                        <div class="form-group">
                            <label for="description">Description</label>
                            <textarea name="description" id="description" class="form-control" 
                                      placeholder="Describe the challenge and what participants need to do..." required></textarea>
                        </div>
                        
                        <div class="form-row">
                            <div class="form-group">
                                <label for="category">Category</label>
                                <select name="category" id="category" class="form-control" required>
                                    <option value="">Select Category</option>
                                    {category_options}
                                </select>
                            </div>
                            
                            <div class="form-group">
                                <label for="difficulty">Difficulty</label>
                                <select name="difficulty" id="difficulty" class="form-control" required>
                                    <option value="1">Easy (⭐)</option>
                                    <option value="2">Medium (⭐⭐)</option>
                                    <option value="3">Hard (⭐⭐⭐)</option>
                                </select>
                            </div>
                        </div>
                        
                        <div class="form-row">
                            <div class="form-group">
                                <label for="flag">Flag</label>
                                <input type="text" name="flag" id="flag" class="form-control" 
                                       placeholder="flag{{example_flag}}" required>
                            </div>
                            
                            <div class="form-group">
                                <label for="value">Points</label>
                                <input type="number" name="value" id="value" class="form-control" 
                                       placeholder="100" min="50" max="1000" value="100" required>
                            </div>
                        </div>
                        
                        <div class="form-group">
                            <label for="challenge_files">Challenge Files (Optional)</label>
                            <input type="file" name="challenge_files" id="challenge_files" class="form-control" 
                                   multiple accept="*/*">
                            <small style="color: #666; margin-top: 0.5rem; display: block;">
                                Upload any files related to this challenge (images, binaries, documents, etc.)
                            </small>
                        </div>
                        
                        <div class="form-group" style="text-align: center; margin-top: 2rem;">
                            <button type="submit" class="btn-admin btn-success">✅ Create Challenge</button>
                            <a href="/admin/challenges" class="btn-admin btn-secondary">❌ Cancel</a>
                        </div>
                    </form>
                </div>
            </div>
        </body>
        </html>
        '''

class AdminLogoutHandler(BaseHandler):
    def get(self):
        # Clear admin session
        admin_token = self.get_secure_cookie("admin_session")
        if admin_token:
            # Log logout action
            session_data = db.validate_admin_session(admin_token.decode('utf-8'), self.request.remote_ip)
            if session_data:
                db.log_admin_action(session_data[0], "LOGOUT", "Admin logout", self.request.remote_ip)
        
        self.clear_cookie("admin_session")
        self.redirect("/admin/login")

class AdminUsersHandler(BaseHandler):
    @admin_required
    def get(self):
        users = db.get_all_users()
        self.write(self.render_admin_users(users))
    
    def render_admin_users(self, users):
        users_html = ""
        for user in users:
            admin_badge = "🛡️ Admin" if user[6] else "👤 User"
            team_name = user[5] if user[5] else "No Team"
            users_html += f'''
            <tr>
                <td>{user[0]}</td>
                <td><strong>{user[1]}</strong></td>
                <td>{user[2]}</td>
                <td>{team_name}</td>
                <td>${user[3]}</td>
                <td>{admin_badge}</td>
                <td>{user[4]}</td>
            </tr>
            '''
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>User Management - Admin Panel</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #000000 0%, #1a1a2e 50%, #16213e 100%);
                    color: #ffffff; min-height: 100vh;
                }}
                .admin-navbar {{
                    background: rgba(0,0,0,0.95); padding: 1rem 2rem; 
                    display: flex; justify-content: space-between; align-items: center;
                    border-bottom: 2px solid #ff6b35;
                }}
                .admin-brand {{ font-size: 1.5rem; font-weight: bold; color: #ff6b35; }}
                .admin-nav {{ display: flex; gap: 2rem; }}
                .admin-nav-link {{ color: #ffffff; text-decoration: none; padding: 0.5rem 1rem; border-radius: 4px; }}
                .admin-nav-link:hover {{ background: rgba(255,107,53,0.2); }}
                .admin-user {{ display: flex; align-items: center; gap: 1rem; }}
                .container {{ max-width: 1200px; margin: 2rem auto; padding: 0 2rem; }}
                .page-header {{ text-align: center; margin-bottom: 3rem; }}
                .page-header h1 {{ color: #ff6b35; font-size: 2.5rem; margin-bottom: 1rem; }}
                .users-table {{ width: 100%; border-collapse: collapse; background: rgba(0,0,0,0.8); border-radius: 15px; overflow: hidden; }}
                .users-table th {{ background: #ff6b35; color: #000; padding: 1rem; text-align: left; font-weight: bold; }}
                .users-table td {{ padding: 1rem; border-bottom: 1px solid #333; }}
                .users-table tr:hover {{ background: rgba(255,107,53,0.1); }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(255,107,53,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(255,107,53,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(255,107,53,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(255,107,53,0.5);
                }}
                .back-nav a {{ 
                    color: #000; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="/admin/dashboard" title="Back to Admin Dashboard">
                    ← 📊
                </a>
            </div>
            
            <nav class="admin-navbar">
                <div class="admin-brand">🛡️ Admin Control Panel</div>
                <div class="admin-nav">
                    <a href="/admin/dashboard" class="admin-nav-link">📊 Dashboard</a>
                    <a href="/admin/challenges" class="admin-nav-link">🎯 Challenges</a>
                    <a href="/admin/users" class="admin-nav-link">👥 Users</a>
                    <a href="/admin/logs" class="admin-nav-link">📋 Activity Logs</a>
                </div>
                <div class="admin-user">
                    <span>👤 {self.admin_user['username']}</span>
                    <a href="/admin/logout" class="admin-nav-link">🚪 Logout</a>
                </div>
            </nav>
            
            <div class="container">
                <div class="page-header">
                    <h1>👥 User Management</h1>
                    <p>Monitor and manage all registered users</p>
                </div>
                
                <table class="users-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Username</th>
                            <th>Email</th>
                            <th>Team</th>
                            <th>Score</th>
                            <th>Role</th>
                            <th>Joined</th>
                        </tr>
                    </thead>
                    <tbody>
                        {users_html if users_html else '<tr><td colspan="7" style="text-align: center; color: #666;">No users found</td></tr>'}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        '''

class AdminTeamsHandler(BaseHandler):
    @admin_required
    def get(self):
        teams = db.get_all_teams_detailed()
        self.write(self.render_admin_teams(teams))
    
    def render_admin_teams(self, teams):
        teams_html = ""
        for team in teams:
            teams_html += f'''
            <tr>
                <td>{team[0]}</td>
                <td><strong>{team[1]}</strong></td>
                <td>"{team[2]}"</td>
                <td>{team[5]}/2</td>
                <td>{team[6] if team[6] else 'No members'}</td>
                <td>${team[3]}</td>
                <td>{team[7]}</td>
                <td>{team[4]}</td>
            </tr>
            '''
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Team Management - Admin Panel</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #000000 0%, #1a1a2e 50%, #16213e 100%);
                    color: #ffffff; min-height: 100vh;
                }}
                .admin-navbar {{
                    background: rgba(0,0,0,0.95); padding: 1rem 2rem; 
                    display: flex; justify-content: space-between; align-items: center;
                    border-bottom: 2px solid #ff6b35;
                }}
                .admin-brand {{ font-size: 1.5rem; font-weight: bold; color: #ff6b35; }}
                .admin-nav {{ display: flex; gap: 2rem; }}
                .admin-nav-link {{ color: #ffffff; text-decoration: none; padding: 0.5rem 1rem; border-radius: 4px; }}
                .admin-nav-link:hover {{ background: rgba(255,107,53,0.2); }}
                .admin-user {{ display: flex; align-items: center; gap: 1rem; }}
                .container {{ max-width: 1200px; margin: 2rem auto; padding: 0 2rem; }}
                .page-header {{ text-align: center; margin-bottom: 3rem; }}
                .page-header h1 {{ color: #ff6b35; font-size: 2.5rem; margin-bottom: 1rem; }}
                .teams-table {{ width: 100%; border-collapse: collapse; background: rgba(0,0,0,0.8); border-radius: 15px; overflow: hidden; }}
                .teams-table th {{ background: #ff6b35; color: #000; padding: 1rem; text-align: left; font-weight: bold; }}
                .teams-table td {{ padding: 1rem; border-bottom: 1px solid #333; }}
                .teams-table tr:hover {{ background: rgba(255,107,53,0.1); }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(255,107,53,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(255,107,53,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(255,107,53,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(255,107,53,0.5);
                }}
                .back-nav a {{ 
                    color: #000; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
            </style>
        </head>
        <body>
            <div class="back-nav">
                <a href="/admin/dashboard" title="Back to Admin Dashboard">
                    ← 📊
                </a>
            </div>
            
            <nav class="admin-navbar">
                <div class="admin-brand">🛡️ Admin Control Panel</div>
                <div class="admin-nav">
                    <a href="/admin/dashboard" class="admin-nav-link">📊 Dashboard</a>
                    <a href="/admin/challenges" class="admin-nav-link">🎯 Challenges</a>
                    <a href="/admin/users" class="admin-nav-link">👥 Users</a>
                    <a href="/admin/logs" class="admin-nav-link">📋 Activity Logs</a>
                </div>
                <div class="admin-user">
                    <span>👤 {self.admin_user['username']}</span>
                    <a href="/admin/logout" class="admin-nav-link">🚪 Logout</a>
                </div>
            </nav>
            
            <div class="container">
                <div class="page-header">
                    <h1>👥 Team Management</h1>
                    <p>Monitor and manage all teams</p>
                </div>
                
                <table class="teams-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Team Name</th>
                            <th>Motto</th>
                            <th>Members</th>
                            <th>Member Names</th>
                            <th>Score</th>
                            <th>Flags</th>
                            <th>Created</th>
                        </tr>
                    </thead>
                    <tbody>
                        {teams_html if teams_html else '<tr><td colspan="8" style="text-align: center; color: #666;">No teams found</td></tr>'}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        '''

class AdminLogsHandler(BaseHandler):
    @admin_required
    def get(self):
        logs = db.get_admin_logs(100)
        self.write(self.render_admin_logs(logs))
    
    def render_admin_logs(self, logs):
        logs_html = ""
        for log in logs:
            action_color = {
                'LOGIN': '#28a745',
                'LOGOUT': '#6c757d', 
                'ADD_CHALLENGE': '#007bff',
                'FAILED_LOGIN': '#dc3545'
            }.get(log[0], '#ffc107')
            
            logs_html += f'''
            <tr>
                <td><span style="color: {action_color}; font-weight: bold;">{log[0]}</span></td>
                <td>{log[1]}</td>
                <td>{log[4] if log[4] else 'System'}</td>
                <td>{log[2]}</td>
                <td>{log[3]}</td>
            </tr>
            '''
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Activity Logs - Admin Panel</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{ 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    background: linear-gradient(135deg, #000000 0%, #1a1a2e 50%, #16213e 100%);
                    color: #ffffff; min-height: 100vh;
                }}
                .admin-navbar {{
                    background: rgba(0,0,0,0.95); padding: 1rem 2rem; 
                    display: flex; justify-content: space-between; align-items: center;
                    border-bottom: 2px solid #ff6b35;
                }}
                .admin-brand {{ font-size: 1.5rem; font-weight: bold; color: #ff6b35; }}
                .admin-nav {{ display: flex; gap: 2rem; }}
                .admin-nav-link {{ color: #ffffff; text-decoration: none; padding: 0.5rem 1rem; border-radius: 4px; }}
                .admin-nav-link:hover {{ background: rgba(255,107,53,0.2); }}
                .admin-user {{ display: flex; align-items: center; gap: 1rem; }}
                .container {{ max-width: 1200px; margin: 2rem auto; padding: 0 2rem; }}
                .page-header {{ text-align: center; margin-bottom: 3rem; }}
                .page-header h1 {{ color: #ff6b35; font-size: 2.5rem; margin-bottom: 1rem; }}
                .logs-table {{ width: 100%; border-collapse: collapse; background: rgba(0,0,0,0.8); border-radius: 15px; overflow: hidden; }}
                .logs-table th {{ background: #ff6b35; color: #000; padding: 1rem; text-align: left; font-weight: bold; }}
                .logs-table td {{ padding: 1rem; border-bottom: 1px solid #333; font-size: 0.9rem; }}
                .logs-table tr:hover {{ background: rgba(255,107,53,0.1); }}
                .back-nav {{
                    position: fixed; top: 50%; left: 20px; transform: translateY(-50%);
                    z-index: 1000; background: rgba(255,107,53,0.9); border-radius: 50px;
                    padding: 15px; cursor: pointer; transition: all 0.3s ease;
                    box-shadow: 0 4px 15px rgba(255,107,53,0.3);
                }}
                .back-nav:hover {{ 
                    background: rgba(255,107,53,1); transform: translateY(-50%) scale(1.1);
                    box-shadow: 0 6px 20px rgba(255,107,53,0.5);
                }}
                .back-nav a {{ 
                    color: #000; text-decoration: none; font-weight: bold; 
                    display: flex; align-items: center; gap: 5px; font-size: 16px;
                }}
            </style>
            <script>
                setTimeout(function(){{ window.location.reload(); }}, 30000); // Auto-refresh every 30 seconds
            </script>
        </head>
        <body>
            <div class="back-nav">
                <a href="/admin/dashboard" title="Back to Admin Dashboard">
                    ← 📊
                </a>
            </div>
            
            <nav class="admin-navbar">
                <div class="admin-brand">🛡️ Admin Control Panel</div>
                <div class="admin-nav">
                    <a href="/admin/dashboard" class="admin-nav-link">📊 Dashboard</a>
                    <a href="/admin/challenges" class="admin-nav-link">🎯 Challenges</a>
                    <a href="/admin/users" class="admin-nav-link">👥 Users</a>
                    <a href="/admin/logs" class="admin-nav-link">📋 Activity Logs</a>
                </div>
                <div class="admin-user">
                    <span>👤 {self.admin_user['username']}</span>
                    <a href="/admin/logout" class="admin-nav-link">🚪 Logout</a>
                </div>
            </nav>
            
            <div class="container">
                <div class="page-header">
                    <h1>📋 Activity Logs</h1>
                    <p>Security audit trail and system monitoring</p>
                </div>
                
                <table class="logs-table">
                    <thead>
                        <tr>
                            <th>Action</th>
                            <th>Details</th>
                            <th>User</th>
                            <th>IP Address</th>
                            <th>Timestamp</th>
                        </tr>
                    </thead>
                    <tbody>
                        {logs_html if logs_html else '<tr><td colspan="5" style="text-align: center; color: #666;">No activity logs found</td></tr>'}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        '''

class FileDownloadHandler(BaseHandler):
    def get(self, file_id):
        if not self.current_user:
            self.redirect("/login")
            return
        
        # Get file information
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT filename, original_filename, file_type
            FROM challenge_file WHERE id = ?
        ''', (file_id,))
        file_info = cursor.fetchone()
        conn.close()
        
        if not file_info:
            self.write("File not found")
            self.set_status(404)
            return
        
        file_path = os.path.join("uploads", file_info[0])
        if not os.path.exists(file_path):
            self.write("File not found on disk")
            self.set_status(404)
            return
        
        # Set headers for file download
        self.set_header('Content-Type', file_info[2] or 'application/octet-stream')
        self.set_header('Content-Disposition', f'attachment; filename="{file_info[1]}"')
        
        # Read and serve file
        with open(file_path, 'rb') as f:
            self.write(f.read())

def make_app():
    return tornado.web.Application([
        # Public routes
        (r"/", MainHandler),
        (r"/login", LoginHandler),
        (r"/register", RegisterHandler),
        (r"/logout", LogoutHandler),
        (r"/teams", TeamsHandler),
        (r"/submit/([0-9]+)", SubmitHandler),
        (r"/scoreboard", ScoreboardHandler),
        (r"/download/([0-9]+)", FileDownloadHandler),
        
        # Admin routes (secured)
        (r"/admin/login", AdminLoginHandler),
        (r"/admin/logout", AdminLogoutHandler),
        (r"/admin/dashboard", AdminDashboardHandler),
        (r"/admin/challenges", AdminChallengesHandler),
        (r"/admin/challenges/add", AdminAddChallengeHandler),
        (r"/admin/users", AdminUsersHandler),
        (r"/admin/teams", AdminTeamsHandler),
        (r"/admin/logs", AdminLogsHandler),
        (r"/admin", tornado.web.RedirectHandler, {"url": "/admin/dashboard"}),
        
        # Static file serving for uploads
        (r"/uploads/(.*)", tornado.web.StaticFileHandler, {"path": "uploads"}),
    ], cookie_secret="rootthebox_flag_frenzy_secret_2025_admin_secure", debug=False)

if __name__ == "__main__":
    print("🚀 Root the Box - Flag Frenzy Edition Starting...")
    print("=" * 60)
    print("🌐 Server: http://localhost:8888")
    print("👤 Admin Login: admin/rootthebox")
    print("🎯 Features:")
    print("   • User Registration & Authentication")
    print("   • Team Creation & Management (Max 2 members)")
    print("   • 8 CTF Challenges across multiple categories")
    print("   • Real-time Scoreboard with auto-refresh")
    print("   • Authentic RootTheBox interface design")
    print("🔧 Press Ctrl+C to stop")
    print("=" * 60)
    
    app = make_app()
    app.listen(8888)
    
    print("✅ Root the Box server started successfully!")
    print("🚀 Navigate to http://localhost:8888 to begin!")
    
    try:
        tornado.ioloop.IOLoop.current().start()
    except KeyboardInterrupt:
        print("\n👋 Root the Box server stopped. Thanks for playing!")