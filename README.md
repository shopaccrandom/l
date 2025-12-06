# Instagram Auto Registration Tool

A web-based tool for automated Instagram account registration with beautiful UI and customizable interface.

## Features

- Beautiful, responsive web interface
- Customizable color schemes (Default, Dark, Light)
- Automated email verification using Mail.tm
- Proxy support for multiple accounts
- Real-time progress tracking
- API response logging

## Deployment on Render.com

1. Fork or clone this repository
2. Create a new Web Service on Render.com
3. Connect your repository
4. Set the following:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`

## Environment Variables

- `PORT`: Port for the web server (automatically set by Render.com)

## Usage

1. Access the web interface
2. Configure your settings (optional)
3. Enter registration parameters:
   - Max wait time in minutes
   - Encrypted password | Instagram password
   - Base username
   - Number of accounts
   - Proxy (optional)
4. Click "Start Registration"
5. Monitor progress in real-time

## Security Note

This tool is for educational purposes only. Automated account creation may violate Instagram's Terms of Service. Use responsibly and at your own risk.

## License

MIT License