import os
from flask import Flask, render_template, redirect, request, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'kantor_pro'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite'
app.config['UPLOAD_FOLDER'] = 'uploads'

db = SQLAlchemy(app)
login_manager = LoginManager(app)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50))
    password = db.Column(db.String(50))
    role = db.Column(db.String(20))

class Pegawai(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100))
    jabatan = db.Column(db.String(100))

class Absensi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100))

class File(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()
        if user:
            login_user(user)
            return redirect('/dashboard')
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

@app.route('/pegawai', methods=['GET','POST'])
@login_required
def pegawai():
    if request.method == 'POST' and current_user.role == 'admin':
        db.session.add(Pegawai(
            nama=request.form['nama'],
            jabatan=request.form['jabatan']
        ))
        db.session.commit()
    data = Pegawai.query.all()
    return render_template('pegawai.html', data=data, user=current_user)

@app.route('/absensi', methods=['GET','POST'])
@login_required
def absensi():
    if request.method == 'POST':
        db.session.add(Absensi(nama=current_user.username))
        db.session.commit()
    data = Absensi.query.all()
    return render_template('absensi.html', data=data)

@app.route('/upload', methods=['GET','POST'])
@login_required
def upload():
    if request.method == 'POST':
        file = request.files['file']
        if file:
            name = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], name))
            db.session.add(File(filename=name))
            db.session.commit()
    data = File.query.all()
    return render_template('upload.html', data=data)

@app.route('/files/<name>')
def files(name):
    return send_from_directory('uploads', name)

@app.route('/logout')
def logout():
    logout_user()
    return redirect('/')

# AUTO SETUP
if not os.path.exists('uploads'):
    os.makedirs('uploads')

with app.app_context():
    db.create_all()
    if not User.query.first():
        db.session.add(User(username="admin", password="123", role="admin"))
        db.session.add(User(username="staff", password="123", role="staff"))
        db.session.commit()

app.run(host='0.0.0.0', port=5000)
