import requests
from flask import Flask, Response, request

app = Flask(__name__)

BASE_URL = "https://tapp1240wv.corp.telma.mg/hermes360/Admin/Launcher/login"

@app.route("/proxy/", defaults={'path': ''})
@app.route("/proxy/<path:path>")
def proxy(path):
    target = f"{BASE_URL}/{path}"
    r = requests.get(target, params=request.args)
    resp = Response(r.content, r.status_code)
    # nettoie les headers bloquants
    for h in ["X-Frame-Options", "Content-Security-Policy"]:
        resp.headers.pop(h, None)
    return resp

if __name__ == "__main__":
    app.run(port=5000)
