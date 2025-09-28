# Updated Admin Pages with Back Navigation

# Updated AdminUsersHandler with back nav
def render_admin_users_with_back_nav(self, users):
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
            /* ... rest of the CSS remains the same ... */
        </style>
    </head>
    <body>
        <div class="back-nav">
            <a href="/admin/dashboard" title="Back to Admin Dashboard">
                ← 📊
            </a>
        </div>
        
        <!-- Rest of the admin users page HTML -->
    </body>
    </html>
    '''

# Similar pattern for all admin pages