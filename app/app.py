import os
import secrets
from urllib.parse import urlparse

import redis
from flask import Flask, jsonify, redirect, request

app = Flask(__name__)

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"}), 200


@app.route("/shorten", methods=["POST"])
def shorten():
    # Fix 2: never crash on a bad or non-JSON body
    data = request.get_json(silent=True) or {}
    original_url = data.get("url")

    if not original_url:
        return jsonify({"error": "Missing URL"}), 400

    # Fix 3: only allow http/https, and require a host
    parsed_url = urlparse(original_url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        return jsonify({"error": "Invalid URL"}), 400

    # Fix 4: atomic write, retry if the code already exists
    while True:
        code = secrets.token_urlsafe(6)
        if r.set(code, original_url, nx=True):
            break

    # Fix 5: return the code and 201 Created
    return jsonify({"code": code, "short_url": f"{request.host_url}{code}"}), 201


@app.route("/<code>")
def follow(code):
    original_url = r.get(code)

    # Fix 1: finish the handler
    if not original_url:
        return jsonify({"error": "Not found"}), 404
    return redirect(original_url, code=302)