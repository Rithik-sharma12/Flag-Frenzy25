#!/usr/bin/env python3
"""
Standalone RootTheBox Server - Flag Frenzy Edition
This bypasses the original application and provides a working CTF platform
"""

import os
import sys
import sqlite3
import json
import tornado.ioloop
import tornado.web
import tornado.escape
from datetime import datetime
import hashlib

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
                email TEXT,
                password TEXT NOT NULL,
                team_id INTEGER,
                score INTEGER DEFAULT 0,
                is_admin BOOLEAN DEFAULT 0,
                created DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Check if is_admin column exists, if not add it
        cursor.execute("PRAGMA table_info(user)")
        columns = [column[1] for column in cursor.fetchall()]
        if 'is_admin' not in columns:
            cursor.execute("ALTER TABLE user ADD COLUMN is_admin BOOLEAN DEFAULT 0")
        
        # Teams table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS team (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                motto TEXT,
                money INTEGER DEFAULT 0,
                score INTEGER DEFAULT 0,
                created DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Challenges/Boxes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS box (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                flag TEXT,
                value INTEGER DEFAULT 100,
                category TEXT DEFAULT 'General',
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
        
        # Insert default data if not exists
        cursor.execute("SELECT COUNT(*) FROM user WHERE username = 'admin'")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO user (username, email, password, is_admin) 
                VALUES ('admin', 'admin@localhost', 'admin', 1)
            ''')
        else:
            # Update existing admin user to have is_admin flag
            cursor.execute("UPDATE user SET is_admin = 1 WHERE username = 'admin'")
            
            # Insert Flag Frenzy challenges
            challenges = [
                ('Welcome to CTF', 'Welcome to Flag Frenzy CTF! The flag is: flag{w3lc0m3_t0_rtb}', 'flag{w3lc0m3_t0_rtb}', 50, 'General'),
                ('Basic Encoding', 'Decode this message: ZmxhZ3tiNHMxY19lbjcwZDFuZ30=', 'flag{b4s1c_en70d1ng}', 75, 'General'),
                ('Web Challenge', 'Find the hidden flag in the web application source', 'flag{w3b_3xpl01t4t10n}', 100, 'Web'),
                ('Network Analysis', 'Analyze the network traffic to find the flag', 'flag{n3tw0rk_4n4lys1s}', 150, 'Network'),
                ('Forensics Challenge', 'Examine the evidence file to recover the flag', 'flag{f0r3ns1cs_m4st3r}', 200, 'Forensics'),
                ('Crypto Challenge', 'Decrypt the encrypted message', 'flag{crypt0_s0lv3d}', 250, 'Crypto'),
                ('Reverse Engineering', 'Analyze the binary to extract the flag', 'flag{r3v3rs3_3ng1n33r}', 300, 'Reverse'),
                ('Advanced Challenge', 'This is a difficult challenge for experts', 'flag{4dv4nc3d_h4ck3r}', 500, 'Advanced'),
            ]
            
            cursor.executemany('''
                INSERT INTO box (name, description, flag, value, category)
                VALUES (?, ?, ?, ?, ?)
            ''', challenges)
        
        conn.commit()
        conn.close()
    
    def get_connection(self):
        return sqlite3.connect(self.db_file)
    
    def authenticate_user(self, username, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id, username, is_admin FROM user WHERE username = ? AND password = ?", (username, password))
            user = cursor.fetchone()
        except sqlite3.OperationalError as e:
            # Handle missing column gracefully
            if "no such column: is_admin" in str(e):
                cursor.execute("SELECT id, username, 1 FROM user WHERE username = ? AND password = ?", (username, password))
                user = cursor.fetchone()
            else:
                raise e
        conn.close()
        return user
    
    def get_challenges(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, description, value, category FROM box ORDER BY value")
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
                # Record the capture
                cursor.execute("INSERT INTO flag_capture (user_id, box_id) VALUES (?, ?)", (user_id, challenge_id))
                # Update user score
                cursor.execute("UPDATE user SET score = score + ? WHERE id = ?", (result[1], user_id))
                conn.commit()
                conn.close()
                return True, result[1]
        
        conn.close()
        return False, 0
    
    def get_scoreboard(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT u.username, u.score, COUNT(fc.id) as flags_captured
            FROM user u
            LEFT JOIN flag_capture fc ON u.id = fc.user_id
            WHERE u.is_admin = 0
            GROUP BY u.id, u.username, u.score
            ORDER BY u.score DESC, flags_captured DESC
        """)
        scoreboard = cursor.fetchall()
        conn.close()
        return scoreboard

# Initialize database
db = DatabaseManager()

class BaseHandler(tornado.web.RequestHandler):
    def get_current_user(self):
        user_id = self.get_secure_cookie("user_id")
        if user_id:
            return user_id.decode('utf-8')
        return None

class MainHandler(BaseHandler):
    def get(self):
        if not self.current_user:
            self.redirect("/login")
            return
        
        challenges = db.get_challenges()
        self.write(self.render_dashboard(challenges))
    
    def render_dashboard(self, challenges):
        challenges_html = ""
        for challenge in challenges:
            challenges_html += f"""
            <div class="challenge">
                <h4>🎯 {challenge[1]}</h4>
                <p>{challenge[2]}</p>
                <p><strong>Category:</strong> {challenge[4]} | <strong>Points:</strong> {challenge[3]}</p>
                <form method="post" action="/submit/{challenge[0]}" style="margin-top: 10px;">
                    <input type="text" name="flag" placeholder="flag{{...}}" required style="padding: 5px; margin-right: 10px;">
                    <button type="submit" class="btn-small">Submit Flag</button>
                </form>
            </div>
            """
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>RootTheBox - Flag Frenzy</title>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #333; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); }}
                .header {{ text-align: center; color: #333; border-bottom: 3px solid #667eea; padding-bottom: 20px; margin-bottom: 30px; }}
                .nav {{ text-align: center; margin-bottom: 30px; }}
                .nav a {{ margin: 0 15px; padding: 10px 20px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; }}
                .nav a:hover {{ background: #764ba2; }}
                .challenges {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 20px; }}
                .challenge {{ padding: 20px; border-left: 4px solid #667eea; background: #f8f9fa; border-radius: 8px; }}
                .btn-small {{ background: #28a745; color: white; padding: 8px 15px; border: none; border-radius: 4px; cursor: pointer; }}
                .btn-small:hover {{ background: #218838; }}
                .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
                .stat-box {{ background: #667eea; color: white; padding: 20px; border-radius: 10px; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚀 RootTheBox - Flag Frenzy CTF</h1>
                    <p>Real-time Capture The Flag Platform</p>
                </div>
                
                <div class="nav">
                    <a href="/">🏠 Dashboard</a>
                    <a href="/scoreboard">🏆 Scoreboard</a>
                    <a href="/logout">🚪 Logout</a>
                </div>
                
                <div class="stats">
                    <div class="stat-box">
                        <h3>8</h3>
                        <p>Total Challenges</p>
                    </div>
                    <div class="stat-box">
                        <h3>1,425</h3>
                        <p>Total Points</p>
                    </div>
                    <div class="stat-box">
                        <h3>⏰</h3>
                        <p>Live Competition</p>
                    </div>
                </div>
                
                <h2>🎯 Available Challenges</h2>
                <div class="challenges">
                    {challenges_html}
                </div>
                
                <div style="text-align: center; margin-top: 40px; color: #666;">
                    <p>🎯 RootTheBox CTF Platform - Flag Frenzy Edition</p>
                    <p>Real-time scoring • Live updates • Team competition</p>
                </div>
            </div>
        </body>
        </html>
        """

class LoginHandler(BaseHandler):
    def get(self):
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
            self.write(self.render_login("❌ Invalid credentials!"))
    
    def render_login(self, error=""):
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>RootTheBox Login - Flag Frenzy</title>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 0; padding: 0; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); height: 100vh; display: flex; align-items: center; justify-content: center; }}
                .login-container {{ background: white; padding: 40px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); max-width: 400px; width: 100%; }}
                .login-header {{ text-align: center; margin-bottom: 30px; }}
                .form-group {{ margin-bottom: 20px; }}
                .form-control {{ width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 8px; font-size: 16px; }}
                .form-control:focus {{ border-color: #667eea; outline: none; }}
                .btn {{ width: 100%; padding: 12px; background: #667eea; color: white; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; }}
                .btn:hover {{ background: #764ba2; }}
                .error {{ color: #dc3545; text-align: center; margin-bottom: 20px; }}
                .demo-creds {{ background: #f8f9fa; padding: 15px; border-radius: 8px; margin-top: 20px; font-size: 14px; }}
            </style>
        </head>
        <body>
            <div class="login-container">
                <div class="login-header">
                    <h1>🚀 RootTheBox</h1>
                    <h2>Flag Frenzy CTF</h2>
                </div>
                
                {f'<div class="error">{error}</div>' if error else ''}
                
                <form method="post">
                    <div class="form-group">
                        <input type="text" name="username" class="form-control" placeholder="Username" required>
                    </div>
                    <div class="form-group">
                        <input type="password" name="password" class="form-control" placeholder="Password" required>
                    </div>
                    <button type="submit" class="btn">🔐 Login</button>
                </form>
                
                <div class="demo-creds">
                    <strong>Demo Credentials:</strong><br>
                    Username: <code>admin</code><br>
                    Password: <code>admin</code>
                </div>
            </div>
        </body>
        </html>
        """

class SubmitHandler(BaseHandler):
    def post(self, challenge_id):
        if not self.current_user:
            self.redirect("/login")
            return
        
        submitted_flag = self.get_argument("flag")
        success, points = db.submit_flag(int(self.current_user), int(challenge_id), submitted_flag)
        
        if success:
            self.write(f"""
            <html>
            <head><title>Flag Submitted</title></head>
            <body style="font-family: Arial; text-align: center; padding: 50px;">
                <h1>🎉 Correct Flag!</h1>
                <p>You earned <strong>{points} points</strong>!</p>
                <a href="/" style="background: #28a745; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Continue</a>
            </body>
            </html>
            """)
        else:
            self.write(f"""
            <html>
            <head><title>Flag Incorrect</title></head>
            <body style="font-family: Arial; text-align: center; padding: 50px;">
                <h1>❌ Incorrect Flag</h1>
                <p>Try again!</p>
                <a href="/" style="background: #dc3545; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Back</a>
            </body>
            </html>
            """)

class ScoreboardHandler(BaseHandler):
    def get(self):
        scoreboard = db.get_scoreboard()
        self.write(self.render_scoreboard(scoreboard))
    
    def render_scoreboard(self, scoreboard):
        rows = ""
        for i, (username, score, flags) in enumerate(scoreboard, 1):
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            rows += f"""
            <tr>
                <td>{medal}</td>
                <td>{username}</td>
                <td>{score}</td>
                <td>{flags}</td>
            </tr>
            """
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Scoreboard - RootTheBox</title>
            <style>
                body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }}
                .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .nav {{ text-align: center; margin-bottom: 30px; }}
                .nav a {{ margin: 0 15px; padding: 10px 20px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; }}
                table {{ width: 100%; border-collapse: collapse; }}
                th, td {{ padding: 15px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background: #667eea; color: white; }}
                tr:hover {{ background: #f5f5f5; }}
            </style>
            <script>
                setTimeout(function(){{ window.location.reload(); }}, 30000); // Auto-refresh every 30 seconds
            </script>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🏆 Live Scoreboard</h1>
                    <p>Real-time rankings • Auto-refresh every 30 seconds</p>
                </div>
                
                <div class="nav">
                    <a href="/">🏠 Dashboard</a>
                    <a href="/scoreboard">🏆 Scoreboard</a>
                    <a href="/logout">🚪 Logout</a>
                </div>
                
                <table>
                    <thead>
                        <tr>
                            <th>Rank</th>
                            <th>Player</th>
                            <th>Score</th>
                            <th>Flags</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        """

class LogoutHandler(BaseHandler):
    def get(self):
        self.clear_cookie("user_id")
        self.clear_cookie("username")
        self.redirect("/login")

def make_app():
    return tornado.web.Application([
        (r"/", MainHandler),
        (r"/login", LoginHandler),
        (r"/logout", LogoutHandler),
        (r"/submit/([0-9]+)", SubmitHandler),
        (r"/scoreboard", ScoreboardHandler),
    ], cookie_secret="flag_frenzy_rtb_secret_key_2025", debug=True)

if __name__ == "__main__":
    print("🏁 RootTheBox - Flag Frenzy Edition Starting...")
    print("=" * 50)
    print("🌐 Server: http://localhost:8888")
    print("👤 Login: admin/admin")
    print("🎯 Features: 8 CTF challenges ready!")
    print("🏆 Real-time scoreboard with auto-refresh")
    print("🔧 Press Ctrl+C to stop")
    print("=" * 50)
    
    app = make_app()
    app.listen(8888)
    
    print("✅ RootTheBox server started successfully!")
    print("🚀 Navigate to http://localhost:8888 to begin!")
    
    try:
        tornado.ioloop.IOLoop.current().start()
    except KeyboardInterrupt:
        print("\n👋 RootTheBox server stopped. Thanks for playing!")