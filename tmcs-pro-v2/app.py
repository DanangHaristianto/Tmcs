from flask import Flask, render_template, request, redirect, session, jsonify
import os, sqlite3, time

app = Flask(__name__)
app.secret_key = "tmcs-secret-key"

BASE = "/sdcard/tmcs_files"
os.makedirs(BASE, exist_ok=True)

DB = "data.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY, cpu INTEGER, ram INTEGER, time TEXT)")
    # default user: admin/admin
    c.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1,'admin','admin')")
    conn.commit()
    conn.close()

def cpu():
    try:
        out = os.popen("top -n 1").read()
        return out[:200]
    except:
        return "N/A"

def ram():
    return os.popen("free -m").read()

def storage():
    return os.popen("df -h").read()

def battery():
    return os.popen("termux-battery-status").read()

def list_files():
    return os.listdir(BASE)

def save_file(f):
    f.save(os.path.join(BASE, f.filename))

def delete_file(name):
    p = os.path.join(BASE, name)
    if os.path.exists(p):
        os.remove(p)

def ai(q):
    q=q.lower()
    if "file" in q: return "Buka menu FILES"
    if "cpu" in q: return "Lihat dashboard"
    if "bersih" in q: return "Hapus file di FILES"
    return "Tidak dikenali"

@app.route("/", methods=["GET","POST"])
def login():
    if request.method=="POST":
        u=request.form["u"]; p=request.form["p"]
        conn=sqlite3.connect(DB); c=conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))
        if c.fetchone():
            session["user"]=u
            return redirect("/dashboard")
        return "Login gagal"
    return render_template("login.html")

@app.route("/dashboard")
def dash():
    if "user" not in session: return redirect("/")
    return render_template("index.html")

@app.route("/api/stats")
def stats():
    return jsonify({
        "cpu": cpu(),
        "ram": ram(),
        "storage": storage(),
        "battery": battery()
    })

@app.route("/files")
def files():
    return render_template("files.html", items=list_files())

@app.route("/upload", methods=["POST"])
def upload():
    f=request.files["file"]
    save_file(f)
    return redirect("/files")

@app.route("/delete/<name>")
def delete(name):
    delete_file(name)
    return redirect("/files")

@app.route("/ai")
def ai_route():
    q=request.args.get("q","")
    return jsonify({"response": ai(q)})

if __name__=="__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)
