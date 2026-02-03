from flask import Flask, render_template, request, jsonify, send_file
import subprocess
import re
import json
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
import os

app = Flask(__name__)

# Store last scan output for report generation
last_scan_output = ""

def parse_nmap_services(output):
    """
    Parse `nmap -sV` output and return a list of services.

    Each service is a dict: {"port": int, "service": str, "version": str}
    """
    services = []
    # Matches lines like: "22/tcp  open  ssh  OpenSSH 7.6p1 Ubuntu"
    pattern = re.compile(r"(\d+)/tcp\s+\S+\s+(\S+)(?:\s+(.*))?")
    for line in output.splitlines():
        m = pattern.match(line.strip())
        if m:
            try:
                port = int(m.group(1))
            except Exception:
                continue
            service = m.group(2)
            version = m.group(3) or ""
            services.append({"port": port, "service": service, "version": version.strip()})
    return services

# ---------------- HOME ----------------
@app.route('/')
def index():
    return render_template('index.html')

# ---------------- NMAP SCAN ----------------
@app.route('/nmap_scan', methods=['POST'])
def nmap_scan():
    global last_scan_output

    data = request.json
    target = data.get('target')

    if not target:
        return jsonify({"output": "No target provided"})

    try:
        cmd = ["nmap", "-sV", target]
        result = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)

        last_scan_output = result

        services = parse_nmap_services(result)
        app.config["LAST_SCAN"] = services

        # 🔍 DEBUG: Check parsed services
        print(app.config["LAST_SCAN"])

        formatted = result + "\n\n[+] Services detected:\n"
        for s in services:
            formatted += f"- Port {s['port']} : {s['service']} ({s['version']})\n"

        return jsonify({"output": formatted})

    except Exception as e:
        return jsonify({"output": str(e)})


# ---------------- WIFI SCAN (SIMULATION) ----------------
@app.route('/wifi_scan', methods=['POST'])
def wifi_scan():
    return jsonify({
        "output": """[+] WiFi Scan Started...
BSSID              PWR  CH   ENC   ESSID
AA:BB:CC:DD:EE:FF  -45  6    WPA2  Home_Network
11:22:33:44:55:66  -62  11   WPA2  Office_WiFi
FF:EE:DD:CC:BB:AA  -78  1    WEP   Guest_AP

[+] Scan Completed
"""
    })

# ---------------- DEAUTH (SIMULATION) ----------------
@app.route('/deauth', methods=['POST'])
def deauth():
    return jsonify({
        "output": """[+] Deauthentication Attack (Simulation)
[*] Sending frames...
[✓] Simulation completed successfully
"""
    })

# ---------------- EXPLOITATION ENGINE ----------------
@app.route('/exploit', methods=['POST'])
def exploit_engine():
    services = app.config.get("LAST_SCAN", [])

    if not services:
        return jsonify({
            "output": "[!] No scan data found. Run Nmap scan first."
        })

    db_path = os.path.join(os.path.dirname(__file__), "exploit_db.json")
    with open(db_path) as f:
        db = json.load(f)

    output = "[+] Exploitation Engine Started\n"

    for s in services:
        service = s["service"].lower()

        if service in db:
            exploit = db[service]
            risk = calculate_risk(float(exploit["cvss"]))

            output += f"""
--------------------------------
Port: {s['port']}
Service: {service}

CVE: {exploit['cve']}
CVSS Score: {exploit['cvss']}
Risk Level: {risk}

Impact: {exploit['impact']}
Mitigation: {exploit['mitigation']}

[✓] Exploitation simulated successfully
"""

    if output.strip() == "[+] Exploitation Engine Started":
        output += "\n[✓] No exploitable services detected."

    return jsonify({"output": output})


# ---------------- RISK CALCULATOR ----------------
def calculate_risk(cvss):
    if cvss >= 9:
        return "Critical"
    elif cvss >= 7:
        return "High"
    elif cvss >= 4:
        return "Medium"
    else:
        return "Low"

# ---------------- PDF REPORT ----------------
@app.route('/report', methods=['POST'])  # ✅ FIXED ROUTE NAME
def generate_report():
    global last_scan_output

    if not last_scan_output:
        return jsonify({"output": "No scan data available. Run Nmap scan first."})

    filename = f"pentest_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    c = canvas.Canvas(filename, pagesize=A4)

    width, height = A4
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "Portable Penetration Testing Kit Report")

    c.setFont("Helvetica", 10)
    c.drawString(50, height - 80, f"Generated on: {datetime.now()}")

    y = height - 120
    c.setFont("Helvetica", 9)

    for line in last_scan_output.split("\n"):
        if y < 50:
            c.showPage()
            c.setFont("Helvetica", 9)
            y = height - 50
        c.drawString(50, y, line)
        y -= 12

    c.save()
    return send_file(filename, as_attachment=True)

# ---------------- MAIN ----------------
if __name__ == '__main__':
    app.run(debug=True)
