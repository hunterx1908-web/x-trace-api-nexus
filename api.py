import os
import requests
from flask import Flask, request, jsonify, render_template_string
from datetime import datetime

app = Flask(__name__)

# 🔑 API Keys Storage
API_KEYS = {}

# 📡 API Endpoints Storage
API_ENDPOINTS = {
    "tg_info": {
        "url": "http://uersxinfo.in/api",
        "key": "jsjdne",
        "type": "uers",
        "term_param": "term",
        "description": "TG Info - Get number from Telegram ID"
    },
    "vehicle_info": {
        "url": "http://uersxinfo.in/api",
        "key": "newd64",
        "type": "veh_numm",
        "term_param": "term",
        "description": "Vehicle Info - Get owner number from vehicle number"
    },
    "number_info": {
        "url": "https://sbsakib.eu.cc/apis/num_info_v1",
        "key": "Adarsh_Aman-paid",
        "type": None,
        "term_param": "num",
        "description": "Number Info - Get details from phone number"
    },
    "aadhaar_info": {
        "url": "https://aadhaar.asurpapa.workers.dev/api",
        "key": "1",
        "type": None,
        "term_param": "aadhaar",
        "description": "Aadhaar Info - Get details from Aadhaar number"
    },
    "pan_info": {
        "url": "https://rohithost.myvipsite.fun/api/api.php",
        "key": "Rohit",
        "type": "pan-info",
        "term_param": "pan",
        "description": "PAN Info - Get details from PAN card"
    }
}

ADMIN_PASSWORD = "admin123"

def is_expired(expiry):
    try:
        return datetime.now() > datetime.strptime(expiry, "%Y-%m-%d")
    except:
        return True

# ==================== ADMIN PANEL ====================
@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    global API_KEYS
    msg = ""
    
    if request.method == 'POST':
        password = request.form.get('password')
        if password != ADMIN_PASSWORD:
            msg = "❌ Wrong Password!"
        else:
            action = request.form.get('action')
            key = request.form.get('key')
            expiry = request.form.get('expiry')
            
            if action == 'add' and key and expiry:
                API_KEYS[key] = {"expiry": expiry}
                msg = f"✅ Key '{key}' added! Expires: {expiry}"
            elif action == 'delete' and key in API_KEYS:
                del API_KEYS[key]
                msg = f"✅ Key '{key}' deleted!"
            elif action == 'update' and key in API_KEYS and expiry:
                API_KEYS[key]['expiry'] = expiry
                msg = f"✅ Key '{key}' updated! New expiry: {expiry}"
            else:
                msg = "❌ Invalid action or key not found!"

    total = len(API_KEYS)
    active = len([k for k, v in API_KEYS.items() if not is_expired(v['expiry'])])
    expired = total - active

    html = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>🔑 Universal API Hub</title>
        <style>
            body { font-family: Arial; background: #0d1117; color: #c9d1d9; padding: 20px; }
            .container { max-width: 900px; margin: auto; background: #161b22; padding: 30px; border-radius: 10px; }
            h1 { color: #58a6ff; }
            .stats { display: flex; gap: 20px; margin: 15px 0; flex-wrap: wrap; }
            .stat-box { background: #0d1117; padding: 15px 25px; border-radius: 8px; border: 1px solid #30363d; }
            .stat-box .num { font-size: 24px; font-weight: bold; }
            .stat-box .label { color: #8b949e; font-size: 14px; }
            .stat-box.active .num { color: #3fb950; }
            .stat-box.expired .num { color: #f85149; }
            input, select { width: 100%; padding: 10px; margin: 5px 0 15px; background: #0d1117; border: 1px solid #30363d; border-radius: 6px; color: #c9d1d9; }
            .btn { padding: 10px 20px; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }
            .btn-add { background: #238636; color: white; }
            .btn-delete { background: #da3633; color: white; }
            .btn-update { background: #1f6feb; color: white; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; }
            th, td { padding: 10px; text-align: left; border-bottom: 1px solid #30363d; }
            .active { color: #3fb950; }
            .expired { color: #f85149; }
            .footer { margin-top: 20px; text-align: center; color: #8b949e; }
            code { background: #0d1117; padding: 2px 6px; border-radius: 4px; color: #58a6ff; }
            .row { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
            .endpoint-box { background: #0d1117; padding: 15px; border-radius: 6px; margin: 10px 0; border-left: 3px solid #58a6ff; }
            .endpoint-box .label { color: #3fb950; font-weight: bold; }
            @media (max-width: 600px) { .row { grid-template-columns: 1fr; } }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🔑 Universal API Hub</h1>
            <p>Manage API keys for all services</p>
            
            <div class="stats">
                <div class="stat-box"><span class="num">{{ total }}</span> <span class="label">Total Keys</span></div>
                <div class="stat-box active"><span class="num">{{ active }}</span> <span class="label">✅ Active</span></div>
                <div class="stat-box expired"><span class="num">{{ expired }}</span> <span class="label">❌ Expired</span></div>
            </div>
            
            {% if msg %}
            <div style="padding:10px;border-radius:6px;background:#0d4420;color:#3fb950;margin:10px 0;">{{ msg }}</div>
            {% endif %}
            
            <div class="row">
                <form method="POST">
                    <input type="hidden" name="action" value="add">
                    <h3>➕ Add New Key</h3>
                    <input type="text" name="key" placeholder="New API Key" required>
                    <input type="date" name="expiry" required>
                    <input type="password" name="password" placeholder="Admin Password" required>
                    <button type="submit" class="btn btn-add">Add Key</button>
                </form>
                
                <form method="POST">
                    <h3>✏️ Update / Delete Key</h3>
                    <select name="key" required>
                        <option value="">-- Select Key --</option>
                        {% for k in keys %}
                        <option value="{{ k }}">{{ k }}</option>
                        {% endfor %}
                    </select>
                    <input type="date" name="expiry" placeholder="New Expiry (optional)">
                    <input type="password" name="password" placeholder="Admin Password" required>
                    <div style="display:flex;gap:10px;">
                        <button type="submit" name="action" value="update" class="btn btn-update">Update Expiry</button>
                        <button type="submit" name="action" value="delete" class="btn btn-delete">Delete Key</button>
                    </div>
                </form>
            </div>
            
            <h2>📋 Current Keys</h2>
            {% if keys %}
            <table>
                <tr><th>Key</th><th>Expiry</th><th>Status</th></tr>
                {% for k, v in keys.items() %}
                <tr>
                    <td><code>{{ k }}</code></td>
                    <td>{{ v.expiry }}</td>
                    <td class="{{ 'active' if not is_expired(v.expiry) else 'expired' }}">
                        {{ '✅ Active' if not is_expired(v.expiry) else '❌ Expired' }}
                    </td>
                </tr>
                {% endfor %}
            </table>
            {% else %}
            <p style="color:#8b949e;">No keys added yet. Add your first key above!</p>
            {% endif %}
            
            <h2>📡 Available APIs</h2>
            {% for name, info in endpoints.items() %}
            <div class="endpoint-box">
                <div><span class="label">{{ name }}</span>: {{ info.description }}</div>
                <div style="color:#8b949e;font-size:13px;margin-top:4px;">
                    GET /api/{{ name }}?key=YOUR_KEY&{{ info.term_param }}=VALUE
                </div>
                <div style="color:#8b949e;font-size:12px;margin-top:2px;">
                    Example: /api/{{ name }}?key=@x_TRACEOWNER&{{ info.term_param }}=example
                </div>
            </div>
            {% endfor %}
            
            <div class="footer">
                Developer: @x_TRACEOWNER | Credit: @x_TRACEOWNER<br>
                <span style="font-size:12px;">Admin Panel: /admin | Password: admin123</span>
            </div>
        </div>
    </body>
    </html>
    '''
    return render_template_string(html, keys=API_KEYS, is_expired=is_expired, msg=msg, total=total, active=active, expired=expired, endpoints=API_ENDPOINTS)

# ==================== UNIVERSAL API ENDPOINT ====================
@app.route('/')
def home():
    return jsonify({
        "status": True,
        "message": "Universal API Hub is working!",
        "developer": "@x_TRACEOWNER",
        "credit": "@x_TRACEOWNER",
        "admin_panel": "/admin",
        "available_apis": list(API_ENDPOINTS.keys())
    })

@app.route('/api/<api_name>')
def universal_api(api_name):
    key = request.args.get('key')
    
    if not key:
        return jsonify({"status": False, "error": "Missing Key!", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 400
    
    if key not in API_KEYS:
        return jsonify({"status": False, "error": "Invalid Key!", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 401
    
    if is_expired(API_KEYS[key]['expiry']):
        return jsonify({"status": False, "error": f"Key expired on {API_KEYS[key]['expiry']}!", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 401
    
    if api_name not in API_ENDPOINTS:
        return jsonify({"status": False, "error": f"API '{api_name}' not found!", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 404
    
    api_info = API_ENDPOINTS[api_name]
    term = request.args.get(api_info['term_param'])
    
    if not term:
        return jsonify({"status": False, "error": f"Missing '{api_info['term_param']}' parameter!", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 400
    
    try:
        params = {'key': api_info['key']}
        if api_info['type']:
            params['type'] = api_info['type']
        params[api_info['term_param']] = term
        
        r = requests.get(api_info['url'], params=params, timeout=15)
        data = r.json()
        
        response = {
            "status": True,
            "api": api_name,
            "data": data,
            "key_info": {
                "key_used": key,
                "expires_on": API_KEYS[key]['expiry'],
                "status": "Active" if not is_expired(API_KEYS[key]['expiry']) else "Expired"
            },
            "developer": "@x_TRACEOWNER",
            "credit": "@x_TRACEOWNER"
        }
        return jsonify(response)
    except:
        return jsonify({"status": False, "error": "Service unavailable", "developer": "@x_TRACEOWNER", "credit": "@x_TRACEOWNER"}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))