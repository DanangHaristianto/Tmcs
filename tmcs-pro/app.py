from flask import Flask, render_template, request, redirect, session, jsonify
import os, sqlite3, hashlib, datetime

app = Flask(__name__)
app.secret_key = "secret123"

# ===== DATABASE =====
def init_db():
    conn = sqlite3.connect("data.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS metrics (id INTEGER PRIMARY KEY, cpu REAL, ram REAL, time TEXT)")
    conn.commit()
    conn.close()
init_db()

def hash_pw(p): return hashlib.sha256(p.encode()).hexdigest()

# ===== AUTH =====
def auth(): return "user" in session

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = hash_pw(request.form["password"])
        conn = sqlite3.connect("data.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))
        user = c.fetchone()
        conn.close()
        if user:
            session["user"] = u
            return redirect("/")
        return "Login gagal"
    return render_template("login.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        u = request.form["username"]
        p = hash_pw(request.form["password"])
        conn = sqlite3.connect("data.db")
        c = conn.cursor()
        c.execute("INSERT INTO users (username,password) VALUES (?,?)",(u,p))
        conn.commit()
        conn.close()
        return redirect("/login")
    return render_template("register.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ===== SYSTEM PARSER =====
def get_ram():
    out = os.popen("free").read().split("\n")
    for l in out:
        if "Mem:" in l:
            p = l.split()
            return round((float(p[2])/float(p[1]))*100,2)
    return 0

def get_cpu():
    out = os.popen("top -n 1").read()
    for l in out.split("\n"):
        if "CPU" in l:
            try:
                val = l.split("%")[0]
                num = ''.join([c for c in val if c.isdigit()])
                return int(num)
            except:
                return 0
    return 0

# ===== SAVE METRIC =====
def save_metric(cpu, ram):
    conn = sqlite3.connect("data.db")
    c = conn.cursor()
    c.execute("INSERT INTO metrics (cpu,ram,time) VALUES (?,?,?)",
              (cpu, ram, str(datetime.datetime.now())))
    conn.commit()
    conn.close()

# ===== HOME =====
@app.route("/")
def home():
    if not auth(): return redirect("/login")
    return render_template("index.html")

# ===== API =====
@app.route("/api/monitor")
def monitor():
    ram = get_ram()
    cpu = get_cpu()
    save_metric(cpu, ram)
    alert = ram > 80
    return jsonify({"ram": ram, "cpu": cpu, "alert": alert})

@app.route("/api/history")
def history():
    conn = sqlite3.connect("data.db")
    c = conn.cursor()
    c.execute("SELECT cpu,ram FROM metrics ORDER BY id DESC LIMIT 50")
    data = c.fetchall()
    conn.close()
    data.reverse()
    return jsonify({
        "cpu":[x[0] for x in data],
        "ram":[x[1] for x in data]
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
