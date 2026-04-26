from flask import Flask, request, redirect
import sqlite3

app = Flask(__name__)

# ===== INIT DATABASE =====
def init_db():
    conn = sqlite3.connect("db.db")
    c = conn.cursor()

    c.execute("CREATE TABLE IF NOT EXISTS user (username TEXT, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS produk (nama TEXT, harga TEXT)")

    # cek user sudah ada belum
    c.execute("SELECT * FROM user")
    if not c.fetchall():
        c.execute("INSERT INTO user VALUES ('admin','123')")

    # cek produk
    c.execute("SELECT * FROM produk")
    if not c.fetchall():
        c.execute("INSERT INTO produk VALUES ('Sepatu','100000')")
        c.execute("INSERT INTO produk VALUES ('Kaos','50000')")
        c.execute("INSERT INTO produk VALUES ('Topi','30000')")

    conn.commit()
    conn.close()

init_db()

# ===== HOME =====
@app.route("/")
def home():
    conn = sqlite3.connect("db.db")
    c = conn.cursor()
    c.execute("SELECT * FROM produk")
    data = c.fetchall()
    conn.close()

    html = "<h1>🛒 TOKOKU</h1><a href='/login'>Login Admin</a><hr>"

    for p in data:
        html += f"<h3>{p[0]}</h3><p>Harga: {p[1]}</p><a href='/beli/{p[0]}'>Beli</a><hr>"

    return html

# ===== LOGIN =====
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = request.form["user"]
        pw = request.form["pw"]

        conn = sqlite3.connect("db.db")
        c = conn.cursor()
        c.execute("SELECT * FROM user WHERE username=? AND password=?", (user,pw))
        data = c.fetchone()
        conn.close()

        if data:
            return redirect("/admin")
        else:
            return "Login gagal"

    return """
    <h2>Login</h2>
    <form method='post'>
    Username: <input name='user'><br>
    Password: <input type='password' name='pw'><br>
    <button>Login</button>
    </form>
    """

# ===== ADMIN =====
@app.route("/admin", methods=["GET","POST"])
def admin():
    if request.method == "POST":
        nama = request.form["nama"]
        harga = request.form["harga"]

        conn = sqlite3.connect("db.db")
        c = conn.cursor()
        c.execute("INSERT INTO produk VALUES (?,?)",(nama,harga))
        conn.commit()
        conn.close()

    return """
    <h2>ADMIN PANEL</h2>
    <form method='post'>
    Nama: <input name='nama'><br>
    Harga: <input name='harga'><br>
    <button>Tambah</button>
    </form>
    <br><a href='/'>Kembali</a>
    """

# ===== BELI =====
@app.route("/beli/<nama>")
def beli(nama):
    return f"Berhasil beli {nama}"

# ===== RUN =====
app.run(host="0.0.0.0", port=8080)
