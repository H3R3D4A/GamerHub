from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'tu_clave_secreta_aqui'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False 

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)

class Game(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(100), nullable=True) # Columna de imagen lista

with app.app_context():
    db.create_all()
    
    if not Game.query.first():
        juegos_iniciales = [
            Game(title="Elden Ring", description="Acción y RPG en un mundo abierto épico.", price=29.99, image="Elden_Ring.jpg"),
            Game(title="Cyberpunk 2077", description="Aventura futurista en Night City.", price=19.99, image="Cyberpunk.jpg"),
            Game(title="Minecraft", description="Construye lo que imagines en un mundo de bloques.", price=26.95, image="Minecraft.jpg"),
            Game(title="EA Sport FC 26", description="El simulador de fútbol más realista.", price=69.99, image="EA_sport_FC_26.jpg"),
            Game(title="Grand Theft Auto 5", description="Recorre los Santos a tu gusto.", price=19.99, image="getea.jpg"),
        ]
        db.session.bulk_save_objects(juegos_iniciales)
        db.session.commit()

# --- Rutas (Se mantienen igual) ---
@app.route('/')
def index():
    query = request.args.get('search')
    juegos = Game.query.filter(Game.title.contains(query)).all() if query else Game.query.all()
    return render_template('index.html', juegos=juegos)

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        hashed_pw = generate_password_hash(request.form['password'])
        new_user = User(username=request.form['username'], password=hashed_pw)
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('¡Registro exitoso!')
            return redirect(url_for('login'))
        except:
            db.session.rollback()
            flash('El usuario ya existe.')
    return render_template('registro.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('index'))
        flash('Credenciales incorrectas.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)