#!/usr/bin/env python3
"""
Render API Server for Bypass Service
Flask REST API for link bypassing
"""

from flask import Flask, request, jsonify
import requests
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# ===== CONFIGURATION =====
API_KEY = "TRW_FREE-GAY-15a92945-9b04-4c75-8337-f2a6007281e9"
API_URL = "https://trw.lat/api/bypass"
PORT = int(os.environ.get('PORT', 5000))

# ===== SUPPORTED WEBSITES LIST =====
SUPPORTED_SITES = {
    "adlink": [
        "linkvertise.com", "lootlinks.com", "lootlabs.gg", "paster.so", 
        "paster.gg", "work.ink", "cuty.io", "cety.io", "boost.ink", 
        "lockr.so", "mendationforc.info"
    ],
    "social": [
        "rekonise.com", "link-unlock.com", "linkunlocker.com", "mboost.me",
        "bst.gg", "booo.st", "social-unlock.com", "socialwolvez.com",
        "sub2get.com", "sub2unlock.com", "sub2unlock.net", "sub4unlock.io",
        "subfinal.com", "unlocknow.net", "ytsubme.com"
    ],
    "paster": [
        "justpaste.it", "paste-drop.com", "pastebin.com", "pastecanyon.com",
        "pastehill.com", "pastemode.com", "rentry.org"
    ],
    "shorteners": [
        "bit.ly", "cl.gy", "goo.gl", "is.gd", "rebrand.ly", "rkns.link",
        "shorter.me", "t.co", "t.ly", "tiny.cc", "tinylink.onl",
        "tinyurl.com", "v.gd"
    ]
}

# ===== HELPER FUNCTIONS =====
def extract_domain(url):
    """Extract domain from URL"""
    try:
        from urllib.parse import urlparse
        hostname = urlparse(url).hostname
        if hostname:
            return hostname.lower().replace('www.', '')
    except:
        pass
    return ""

def check_support(url):
    """Check if URL is from supported service"""
    domain = extract_domain(url)
    for category, sites in SUPPORTED_SITES.items():
        for site in sites:
            if site in domain:
                return True, category, site
    return False, None, None

def bypass_url(url):
    """Bypass URL using TRW API"""
    try:
        params = {'apikey': API_KEY, 'url': url}
        r = requests.get(API_URL, params=params, timeout=15)
        
        if r.status_code == 200:
            data = r.json()
            if isinstance(data, dict):
                # Try different response formats
                for key in ['bypassed', 'url', 'result', 'destination', 'data']:
                    if key in data and data[key]:
                        return True, data[key]
            return True, str(data)
        else:
            return False, f"API Error: {r.status_code}"
    except Exception as e:
        return False, f"Error: {str(e)}"

# ===== API ENDPOINTS =====

@app.route('/', methods=['GET'])
def home():
    """Home endpoint - API info"""
    return jsonify({
        "name": "Bypass API",
        "version": "1.0.0",
        "description": "Link bypass API powered by TRW",
        "endpoints": {
            "/": "GET - This info",
            "/bypass": "POST - Bypass a link",
            "/bypass?url=<url>": "GET - Bypass a link",
            "/support": "GET - List supported websites",
            "/health": "GET - Health check"
        },
        "status": "operational"
    })

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/support', methods=['GET'])
def support():
    """Get list of supported websites"""
    return jsonify({
        "total": sum(len(sites) for sites in SUPPORTED_SITES.values()),
        "categories": SUPPORTED_SITES
    })

@app.route('/bypass', methods=['GET', 'POST'])
def bypass():
    """Bypass endpoint - Accepts URL parameter"""
    # Get URL from request
    if request.method == 'POST':
        data = request.get_json()
        url = data.get('url') if data else None
    else:  # GET
        url = request.args.get('url')
    
    # Validate URL
    if not url:
        return jsonify({
            "success": False,
            "error": "Missing URL parameter",
            "usage": {
                "GET": "/bypass?url=<encoded_url>",
                "POST": "/bypass with JSON {'url': 'your_url'}"
            }
        }), 400
    
    # Check if URL is from supported service
    supported, category, site = check_support(url)
    
    # Process bypass
    success, result = bypass_url(url)
    
    response = {
        "success": success,
        "url": url,
        "result": result if success else None,
        "error": None if success else result,
        "supported": supported,
        "category": category if supported else None,
        "service": site if supported else None,
        "timestamp": datetime.now().isoformat()
    }
    
    status_code = 200 if success else 400
    return jsonify(response), status_code

@app.route('/bypass/batch', methods=['POST'])
def bypass_batch():
    """Batch bypass - Process multiple URLs"""
    data = request.get_json()
    if not data or 'urls' not in data:
        return jsonify({
            "success": False,
            "error": "Missing urls parameter",
            "usage": {"urls": ["url1", "url2", "url3"]}
        }), 400
    
    urls = data['urls']
    if not isinstance(urls, list):
        return jsonify({
            "success": False,
            "error": "urls must be a list"
        }), 400
    
    results = []
    for url in urls:
        success, result = bypass_url(url)
        supported, category, site = check_support(url)
        results.append({
            "url": url,
            "success": success,
            "result": result if success else None,
            "error": None if success else result,
            "supported": supported,
            "category": category if supported else None,
            "service": site if supported else None
        })
    
    return jsonify({
        "success": True,
        "total": len(results),
        "results": results,
        "timestamp": datetime.now().isoformat()
    })

# ===== ERROR HANDLERS =====
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Endpoint not found",
        "available_endpoints": ["/", "/health", "/support", "/bypass", "/bypass/batch"]
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500

# ===== MAIN =====
if __name__ == '__main__':
    logger.info(f"Starting Bypass API server on port {PORT}")
    app.run(host='0.0.0.0', port=PORT, debug=False)