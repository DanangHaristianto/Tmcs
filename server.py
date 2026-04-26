cat > server.py << 'EOF'
from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

DB = "app.db"

def db():
    return sqlite3.connect(DB)

def init():
    conn = db()
    c = conn.cursor()

    c.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, user TEXT, content TEXT)')

    conn.commit()
    conn.close()

# REGISTER
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    conn = db()
    c = conn.cursor()
    c.execute("INSERT INTO users (username,password) VALUES (?,?)",
              (data["u"], data["p"]))
    conn.commit()
    conn.close()
    return jsonify({"msg":"ok"})

# LOGIN
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    conn = db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?",
              (data["u"], data["p"]))
    r = c.fetchone()
    conn.close()
    return jsonify({"status": bool(r)})

# TAMBAH CATATAN
@app.route("/addnote", methods=["POST"])
def addnote():
    data = request.json
    conn = db()
    c = conn.cursor()
    c.execute("INSERT INTO notes (user,content) VALUES (?,?)",
              (data["u"], data["c"]))
    conn.commit()
    conn.close()
    return jsonify({"msg":"saved"})

# AMBIL CATATAN
@app.route("/notes/<user>")
def notes(user):
    conn = db()
    c = conn.cursor()
    c.execute("SELECT content FROM notes WHERE user=? ORDER BY id DESC", (user,))
    data = c.fetchall()
    conn.close()
    return jsonify(data)

if __name__ == "__main__":
    init()
    app.run(host="0.0.0.0", port=5000)
EOF
