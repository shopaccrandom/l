from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sys
import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
import random
from time import sleep
import json
import re
import threading
import os
from datetime import datetime

# Import the registration logic from the original file
# We'll need to adapt the classes and functions

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Global variables for session management
registration_status = {}
registration_logs = {}
registration_responses = {}

# Color schemes for customization
color_schemes = {
    'default': {
        'primary': '#8A2BE2',
        'secondary': '#FF69B4',
        'accent': '#FFD700',
        'background': '#F0E68C',
        'text': '#000000'
    },
    'dark': {
        'primary': '#2D1B69',
        'secondary': '#8B0000',
        'accent': '#FFD700',
        'background': '#1a1a1a',
        'text': '#ffffff'
    },
    'light': {
        'primary': '#E6E6FA',
        'secondary': '#FFB6C1',
        'accent': '#FFFF00',
        'background': '#FFFFFF',
        'text': '#000000'
    }
}

# Adapted constants and functions from the original code
den = "\033[1;90m"
luc = "\033[1;32m"
trang = "\033[1;37m"
red = "\033[1;31m"
vang = "\033[1;33m"
tim = "\033[1;35m"
lamd = "\033[1;34m"
lam = "\033[1;36m"

Domain = [
    'nguyenhoang', 'tranthanhhai', 'leminhkhanh', 'phamthanhdat', 'hoangtrungnghia',
    'dangphucanh', 'vothithu', 'phanquanghuy', 'huynhngocmai', 'dothanhlong',
    'buivananh', 'hothithao', 'ngominhhai', 'duongduckhanh', 'lythanhvinh',
    'nguyenthithuy', 'tranvandung', 'lehoangnam', 'phamthithao', 'hoangminhchau'
]

passw = [
    'explanation1', 'hypothesize1', 'combination1', 'personality1', 'calculation1'
]

max_wait_time = 300
account_counter = 0

INSTAGRAM_HOME = "https://www.instagram.com/"
DEFAULT_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
              "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36")

# Adapted functions (simplified versions for web context)
def generate_random_device_info():
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ]

    device_info = {
        'user_agent': random.choice(user_agents),
        'viewport': "1920x1080",
        'platform': random.choice(["Windows", "macOS", "Linux"]),
        'mid': ''.join(random.choices('abcdefghijklmnopqrstuvwxyz0123456789', k=32)),
        'ig_did': str(random.randint(1000000000000000000, 9999999999999999999)),
        'datr': ''.join(random.choices('abcdefghijklmnopqrstuvwxyz0123456789', k=24)),
        'ig_nrcb': '1',
        'ps_l': '1',
        'ps_n': '1',
        'x_asbd_id': str(random.randint(100000, 999999)),
        'x_ig_app_id': '936619743392459',
        'x_ig_www_claim': '0',
        'x_instagram_ajax': str(random.randint(1000000000, 9999999999)),
        'x_web_session_id': ''.join(random.choices('abcdefghijklmnopqrstuvwxyz0123456789', k=12)),
        'sec_ch_ua': '"Chromium";v="120", "Not-A.Brand";v="99"',
        'sec_ch_ua_full_version_list': '"Chromium";v="120.0.0.0", "Not-A.Brand";v="99.0.0.0"',
        'sec_ch_ua_mobile': '?0',
        'sec_ch_ua_platform': f'"{random.choice(["Windows", "macOS", "Linux"])}"',
        'accept_language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
        'sec_ch_ua_arch': '"x86"',
        'sec_ch_ua_bitness': '"64"',
        'device_memory': '8',
        'dpr': '1',
        'viewport_width': '1920',
        'viewport_height': '1080',
    }
    return device_info

def get_current_ip(proxy=None):
    try:
        response = requests.get('https://api.ipify.org?format=json', proxies=proxy, timeout=10)
        if response.status_code == 200:
            return response.json().get('ip')
    except Exception as e:
        print(f"Error getting IP: {e}")
    return None

def check_proxy_status(proxy_dict):
    if not proxy_dict:
        return False, "No proxy"

    try:
        real_ip = get_current_ip()
        if not real_ip:
            return False, "Cannot get real IP"

        proxy_ip = get_current_ip(proxy_dict)
        if not proxy_ip:
            return False, "Proxy not working"

        if proxy_ip != real_ip:
            return True, f"Proxy working - IP: {proxy_ip}"
        else:
            return False, "Proxy not changing IP"
    except Exception as e:
        return False, f"Proxy check error: {e}"

def validate_proxy(proxy_str):
    try:
        parts = proxy_str.split(':')
        if len(parts) == 4:
            ip, port, user, password = parts
            proxy = {
                'http': f'http://{user}:{password}@{ip}:{port}',
                'https': f'http://{user}:{password}@{ip}:{port}'
            }
        elif len(parts) == 2:
            ip, port = parts
            proxy = {
                'http': f'http://{ip}:{port}',
                'https': f'http://{ip}:{port}'
            }
        else:
            return None, "Invalid proxy format"

        is_working, status = check_proxy_status(proxy)
        return proxy if is_working else None, status
    except Exception as e:
        return None, f"Proxy validation error: {e}"

# Web-adapted MailTM class
class WebMailTM:
    def __init__(self, session_id):
        self.base_url = "https://api.mail.tm"
        self.token = None
        self.account_id = None
        self.session_id = session_id
        self.headers = {
            'User-Agent': DEFAULT_UA,
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }

    def log(self, message):
        if self.session_id not in registration_logs:
            registration_logs[self.session_id] = []
        registration_logs[self.session_id].append(message)

    def add_response(self, response_data):
        if self.session_id not in registration_responses:
            registration_responses[self.session_id] = []
        registration_responses[self.session_id].append(json.dumps(response_data, indent=2))

    def get_domains(self):
        try:
            response = requests.get(f"{self.base_url}/domains", headers=self.headers)
            if response.status_code == 200:
                data = response.json()
                domains = data.get('hydra:member', [])
                if domains:
                    return domains[0]['domain']
            self.log(f"Cannot find domain")
            return None
        except Exception as e:
            self.log(f"Error: {e}")
            return None

    def create_account(self, email, password):
        try:
            data = {"address": email, "password": password}
            response = requests.post(f"{self.base_url}/accounts", json=data, headers=self.headers)
            if response.status_code in [200, 201]:
                account_data = response.json()
                self.account_id = account_data.get('id')
                self.log(f"Email account created: {email}")
                return True
            else:
                self.log(f"Failed to create email account: {response.status_code}")
                return False
        except Exception as e:
            self.log(f"Error creating email: {e}")
            return False

    def get_token(self, email, password):
        try:
            data = {"address": email, "password": password}
            response = requests.post(f"{self.base_url}/token", json=data, headers=self.headers)
            if response.status_code in [200, 201]:
                token_data = response.json()
                self.token = token_data.get('token')
                self.headers['Authorization'] = f"Bearer {self.token}"
                self.log("Token obtained successfully")
                return True
            else:
                self.log(f"Failed to get token: {response.status_code}")
                return False
        except Exception as e:
            self.log(f"Error getting token: {e}")
            return False

    def wait_for_verification_code(self, email, password):
        self.log("Connecting to email account...")
        if not self.get_token(email, password):
            self.log("Cannot connect to email account")
            return None
        self.log(f"Connected to email: {email}")
        self.log("Waiting for verification code...")

        check_interval = 5
        max_checks = max_wait_time // check_interval

        for check in range(max_checks):
            remaining_time = max_wait_time - (check * check_interval)
            minutes = remaining_time // 60
            seconds = remaining_time % 60
            self.log(f"Waiting for verification code... {minutes:02d}:{seconds:02d}")

            latest_message = self.get_latest_message()
            if latest_message:
                verification_code = self.extract_verification_code(latest_message)
                if verification_code:
                    self.log(f"Verification code received: {verification_code}")
                    return verification_code
            sleep(check_interval)

        self.log("Timeout waiting for verification code")
        return None

    def get_messages(self, page=1):
        try:
            params = {'page': page}
            response = requests.get(f"{self.base_url}/messages", headers=self.headers, params=params)
            if response.status_code == 200:
                return response.json()
            else:
                self.log(f"Failed to get messages: {response.status_code}")
                return None
        except Exception as e:
            self.log(f"Error getting messages: {e}")
            return None

    def get_message_detail(self, message_id):
        try:
            response = requests.get(f"{self.base_url}/messages/{message_id}", headers=self.headers)
            if response.status_code == 200:
                return response.json()
            else:
                self.log(f"Failed to get message detail: {response.status_code}")
                return None
        except Exception as e:
            self.log(f"Error getting message detail: {e}")
            return None

    def get_latest_message(self):
        try:
            messages_data = self.get_messages()
            if not messages_data:
                return None

            messages = messages_data.get('hydra:member', [])
            if not messages:
                return None

            messages.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
            latest_message = messages[0]
            self.log(f"Found latest message - ID: {latest_message['id']}")
            message_detail = self.get_message_detail(latest_message['id'])
            return message_detail
        except Exception as e:
            self.log(f"Error in get_latest_message: {e}")
            return None

    def extract_verification_code(self, message):
        if not message:
            return None

        text_content = message.get('text', '')
        intro_content = message.get('intro', '')
        html_content = ' '.join(message.get('html', [])) if message.get('html') else ''
        all_content = text_content + " " + intro_content + " " + html_content

        codes = re.findall(r'\b\d{6}\b', all_content)
        if codes:
            return codes[0]

        patterns = [
            r'code[:\s]*(\d{4,8})',
            r'mã[:\s]*(\d{4,8})',
            r'verification[:\s]*(\d{4,8})',
            r'(\d{6})',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, all_content, re.IGNORECASE)
            if matches:
                return matches[0]

        return None

# Simplified registration functions for web
def create_email_account_web(session_id):
    signals = WebSignals(session_id)
    domains = domains_web(signals)
    if not domains:
        signals.log_signal("Cannot get domain!")
        return None, None

    random_domain = random.choice(Domain)
    random_word = random.choice(passw)
    random_number = random.randint(156, 168953)
    domain_user = f'{random_domain}{random_number}'
    pass_user = f'{random_word}{random_number}'
    email = f'{domain_user}@{domains}'

    mail_client = WebMailTM(session_id)
    if mail_client.create_account(email, pass_user):
        return email, pass_user
    return None, None

def domains_web(signals):
    headers = {'Referer': 'https://mail.tm/', 'User-Agent': DEFAULT_UA}
    try:
        domains_data = requests.get('https://api.mail.tm/domains', headers=headers).json()
        if 'hydra:member' in domains_data:
            domain = domains_data['hydra:member'][0]['domain']
            return domain
        else:
            signals.log_signal('Error getting domain')
            return None
    except:
        signals.log_signal('Error getting domain')
        return None

class WebSignals:
    def __init__(self, session_id):
        self.session_id = session_id

    def log_signal(self, message):
        if self.session_id not in registration_logs:
            registration_logs[self.session_id] = []
        registration_logs[self.session_id].append(message)

    def response_signal(self, response_data):
        if self.session_id not in registration_responses:
            registration_responses[self.session_id] = []
        registration_responses[self.session_id].append(json.dumps(response_data, indent=2))

    def progress_signal(self, progress):
        if self.session_id not in registration_status:
            registration_status[self.session_id] = {'progress': 0, 'logs': [], 'responses': []}
        registration_status[self.session_id]['progress'] = progress

    def finished_signal(self):
        if self.session_id in registration_status:
            registration_status[self.session_id]['progress'] = 100

@app.route('/')
def index():
    color_scheme = session.get('color_scheme', 'default')
    return render_template('index.html', color_scheme=color_schemes[color_scheme])

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        color_scheme = request.form.get('color_scheme', 'default')
        session['color_scheme'] = color_scheme
        return redirect(url_for('index'))
    return render_template('settings.html', color_schemes=color_schemes)

@app.route('/start_registration', methods=['POST'])
def start_registration():
    data = request.json
    session_id = str(random.randint(100000, 999999))

    # Start registration in background thread
    thread = threading.Thread(target=run_registration, args=(data, session_id))
    thread.daemon = True
    thread.start()

    return jsonify({'session_id': session_id, 'status': 'started'})

@app.route('/registration_status/<session_id>')
def get_registration_status(session_id):
    status = registration_status.get(session_id, {'progress': 0, 'logs': [], 'responses': []})
    return jsonify(status)

@app.route('/logs/<session_id>')
def get_logs(session_id):
    logs = registration_logs.get(session_id, [])
    return jsonify({'logs': logs})

@app.route('/responses/<session_id>')
def get_responses(session_id):
    responses = registration_responses.get(session_id, [])
    return jsonify({'responses': responses})

def run_registration(params, session_id):
    signals = WebSignals(session_id)
    signals.log_signal("Starting registration process...")

    try:
        # Parse parameters
        max_wait_minutes = params.get('max_wait_minutes', 5)
        global max_wait_time
        max_wait_time = max_wait_minutes * 60

        enc_input = params.get('enc_input', '')
        if '|' not in enc_input:
            signals.log_signal("Invalid format! Please use <enc_pass|pass> format")
            signals.finished_signal()
            return

        enc_password, instagram_password = enc_input.split('|', 1)
        base_username = params.get('base_username', 'user')
        num_accounts = params.get('num_accounts', 1)
        proxy_str = params.get('proxy', '')

        # Handle proxy
        proxy_list = []
        if proxy_str:
            if proxy_str.startswith('file:'):
                # Load from file (simplified - would need to implement file reading)
                signals.log_signal("File proxy loading not implemented in web version")
            else:
                proxy, status = validate_proxy(proxy_str)
                if proxy:
                    proxy_list = [proxy_str]
                    signals.log_signal(f"Proxy configured: {status}")
                else:
                    signals.log_signal(f"Proxy error: {status}")
                    signals.finished_signal()
                    return

        # Process accounts
        for i in range(num_accounts):
            signals.log_signal(f"\n=== Creating account {i+1} ===")
            signals.progress_signal(int((i / num_accounts) * 100))

            # Create email account
            email, email_password = create_email_account_web(session_id)
            if not email or not email_password:
                signals.log_signal("Failed to create email account")
                continue

            # Generate device info
            device_info = generate_random_device_info()
            signals.log_signal(f"Generated device info for {device_info['platform']}")

            # Get proxy for this account
            proxy = None
            if proxy_list:
                proxy_str = proxy_list[i % len(proxy_list)]
                proxy, _ = validate_proxy(proxy_str)

            # Simplified registration steps (would need full Instagram API implementation)
            signals.log_signal("Registration steps would go here...")
            signals.log_signal(f"Email: {email}")
            signals.log_signal(f"Username: {base_username}{i}")
            signals.log_signal(f"Password: {instagram_password}")

            # Simulate some processing time
            sleep(2)

            signals.log_signal("Account creation completed (simplified)")

        signals.progress_signal(100)
        signals.log_signal("Registration process completed!")

    except Exception as e:
        signals.log_signal(f"Error during registration: {str(e)}")

    signals.finished_signal()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))