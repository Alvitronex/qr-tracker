from flask import Flask, request, render_template_string, redirect
import requests
import datetime
import os

app = Flask(__name__)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Recurso de la clase</title>
</head>
<body>
    <h1>Exito</h1>
    <p>Gracias </p>
</body>
</html>
"""

def get_client_ip(req):
    ip = req.headers.get('X-Forwarded-For', req.remote_addr)
    if ip and ',' in ip:
        ip = ip.split(',')[0].strip()
    return ip

def geolocate_ip(ip):
    try:
        url = f"http://ip-api.com/json/{ip}?fields=status,country,regionName,city,lat,lon,isp,query"
        resp = requests.get(url, timeout=5)
        data = resp.json()
        if data.get("status") == "success":
            return {
                "ip": data.get("query"),
                "country": data.get("country"),
                "region": data.get("regionName"),
                "city": data.get("city"),
                "lat": data.get("lat"),
                "lon": data.get("lon"),
                "isp": data.get("isp"),
            }
        else:
            return {"error": "Geolocalización fallida", "raw": data}
    except Exception as e:
        return {"error": str(e)}

def log_visit(info):
    timestamp = datetime.datetime.utcnow().isoformat()
    line = f"[{timestamp} UTC] {info}\n"
    print(line.strip(), flush=True)

@app.route("/", methods=["GET"])
def index():
    client_ip = get_client_ip(request)
    user_agent = request.headers.get("User-Agent", "Desconocido")
    geo = geolocate_ip(client_ip)

    info = {
        "ip": client_ip,
        "user_agent": user_agent,
        "geo": geo
    }

    log_visit(info)

    # Página que ve el alumno
    return render_template_string(HTML_PAGE)

# Ruta opcional: redirigir a otro sitio después de registrar datos
@app.route("/redir", methods=["GET"])
def redir():
    client_ip = get_client_ip(request)
    user_agent = request.headers.get("User-Agent", "Desconocido")
    geo = geolocate_ip(client_ip)
    info = {
        "ip": client_ip,
        "user_agent": user_agent,
        "geo": geo
    }
    log_visit(info)

    destino = os.environ.get("DESTINO_REDIRECT", "https://www.google.com")
    return redirect(destino)

if __name__ == "__main__":
    # Para desarrollo local
    app.run(host="0.0.0.0", port=5000)
