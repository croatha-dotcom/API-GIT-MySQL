import secrets
from flask import Flask, jsonify, request, render_template, redirect, url_for, session
from routes.routes import rutas
# Importamos la función clave para validar el usuario y generar la API-Key
from models.db_mdl import get_db, Usuario, valida_usuario

# ----------------------------------------------------
# Configuración Inicial de Flask
# ----------------------------------------------------
app = Flask(__name__, template_folder='templates', static_folder='static')
app.register_blueprint(rutas, url_prefix="/api")

# Configuración obligatoria de clave secreta para gestionar las sesiones
app.secret_key = secrets.token_hex(24)


# ----------------------------------------------------
# 4) Completar el archivo “app.py” para dar la bienvenida
# ----------------------------------------------------

@app.route("/")
def index():
    """Ruta de bienvenida: Redirige al dashboard si hay sesión, sino al login."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


# ----------------------------------------------------
# 2) Completar el archivo login (Ruta /login)
# ----------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    msg_out = ""

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = valida_usuario(username, password)

        if user:
            usrNfo = user.to_dict()
            session['user_id'] = usrNfo["id"]
            session["api_key"] = usrNfo["api_key"]
            return redirect(url_for('dashboard'))

        if not user:
            error = "el campo no puede estar vacío"
            return render_template('login.html', error=error)
        return render_template('login.html', user=user)

    return render_template('login.html', message=msg_out)

# ----------------------------------------------------
# 3) Completar el archivo “dashboard” (Ruta /dashboard)
# ----------------------------------------------------

@app.route("/dashboard")
def dashboard():
    """Muestra el uso del API y la clave API-Key si el usuario está logueado."""
    # Requiere que el usuario esté autenticado para acceder
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Renderiza el dashboard.html, que accederá a session['api_key'] y session['user_id']
    return render_template("dashboard.html")


@app.route("/logout")
def logout():
    try:
        with get_db() as db:
            user = db.query(Usuario).filter(Usuario.id == session["user_id"]).first()
        if user:
            user.api_key = ""

        db.commit()

        session.pop("user_id", None)
        return redirect(url_for("index"))
    except Exception as e:
        return {"error": str(e)}

# ----------------------------------------------------
# Ruta de prueba de API-Key (Mantenida del adjunto original)
# ----------------------------------------------------
@app.route("/usuario", methods=["GET"])
def usuario():
    usrnm = request.args.get("usuario")
    passwd = request.args.get("password")

    try:
        dtUsr = valida_usuario(usrnm, passwd)

        if dtUsr:
            return jsonify(dtUsr.to_dict())
        else:
            return jsonify({"error": "Credenciales inválidas"}), 401
    except Exception as e:
        print(f"Error al listar usuarios: {e}")
        return jsonify({"error": "Error interno del servidor al listar usuarios. Verifique la DB."}), 500


if __name__ == "__main__":
    app.run(debug=True)