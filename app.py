from functools import wraps
from flask import Flask, request, jsonify
from flask_cors import CORS
from cachetools import TTLCache
import lib2
import json
import asyncio
import traceback

app = Flask(__name__)
CORS(app)

cache = TTLCache(maxsize=100, ttl=300)
MAIN_KEY = "DRAGON-TEAM"

def cached_endpoint(ttl=300):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = (request.path, tuple(request.args.items()))
            if cache_key in cache:
                return cache[cache_key]
            else:
                result = func(*args, **kwargs)
                cache[cache_key] = result
                return result
        return wrapper
    return decorator

@app.route('/info', methods=['GET'])
@cached_endpoint()
def get_account_info():
    uid = request.args.get('uid')
    key = request.args.get('key')
    
    if not uid:
        response = {
            "error": "Missing parameter",
            "message": "Please provide 'uid' parameter"
        }
        return jsonify(response), 400
    
    if key != MAIN_KEY:
        response = {
            "error": "Invalid API key",
            "message": "Please provide valid 'key' parameter"
        }
        return jsonify(response), 403
    
    if not uid.isdigit():
        response = {
            "error": "Invalid UID",
            "message": "UID must contain only numbers"
        }
        return jsonify(response), 400

    try:
        supported_regions = ["ME"]
        
        for region in supported_regions:
            try:
                return_data = asyncio.run(lib2.GetAccountInformation(uid, "7", region, "/GetPlayerPersonalShow"))
                
                if return_data and not return_data.get("error"):
                    return jsonify(return_data), 200
                    
            except Exception as e:
                print(f"Error in region {region}: {str(e)}")
                continue
        
        response = {
            "error": "Player not found",
            "message": f"Player with UID {uid} was not found"
        }
        return jsonify(response), 404
        
    except Exception as e:
        response = {
            "error": "Connection failed",
            "message": str(e)
        }
        return jsonify(response), 503

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "status": "Free Fire API is running!",
        "endpoint": "/info?uid=UID&key=S1X-TEAM",
        "example": "/info?uid=2129828082&key=S1X-TEAM"
    })

if __name__ == '__main__':
    app.run(port=13522, host='0.0.0.0', debug=True)