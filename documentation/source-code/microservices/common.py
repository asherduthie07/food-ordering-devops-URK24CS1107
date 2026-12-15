import os
import requests
from flask import jsonify

PORTS = {"user": 5001, "menu": 5002, "order": 5003,
         "payment": 5004, "delivery": 5005, "billing": 5006}

class ServiceError(Exception):
    def __init__(self, status, data):
        self.status = status
        self.data = data

def call(service, path, method="GET", data=None):
    base = os.getenv(service.upper() + "_URL", f"http://127.0.0.1:{PORTS[service]}")
    try:
        response = requests.request(method, base + path, json=data, timeout=3)
        result = response.json()
    except (requests.RequestException, ValueError):
        raise ServiceError(503, {"error": f"{service} service unavailable"})
    if not response.ok:
        raise ServiceError(response.status_code, result)
    return result

def configure(app):
    @app.errorhandler(ServiceError)
    def handle_error(error):
        return jsonify(error.data), error.status
    return app
