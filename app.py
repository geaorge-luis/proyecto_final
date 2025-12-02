from flask import Flask, render_template, redirect, url_for, request, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from functools import wraps

# Aplicación Flask principal (app.py)
# Sistema web para la gestión de inscripciones y notas del Instituto de Innovación y Tecnología.
# Desarrollado para ejecutarse en Visual Studio Code con Python y Bootstrap en las plantillas.

app = Flask(__name__)
app.config["SECRET_KEY"] = "clave-secreta-desarrollo"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///sistema_notas.db"  # Puede adaptarse a MySQL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# --------------------------
# MODELOS DE BASE DE DATOS
# --------------------------

class Estudiante(db.Model):
    __tablename__ = "estudiante"
    ci = db.Column(db.String(20), primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telefono = db.Column(db.String(50))
    direccion = db.Column(db.String(200))

    inscripciones = db.relationship("Inscripcion", back_populates="estudiante")
    notas = db.relationship("Nota", back_populates="estudiante")

class Docente(db.Model):
    __tablename__ = "docente"
    ci = db.Column(db.String(20), primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    especialidad = db.Column(db.String(120))
    email = db.Column(db.String(120))

    asignaciones = db.relationship("Asignacion", back_populates="docente")

class Materia(db.Model):
    __tablename__ = "materia"
    cod_materia = db.Column(db.String(20), primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    creditos = db.Column(db.Integer, default=0)

    asignaciones = db.relationship("Asignacion", back_populates="materia")
    notas = db.relationship("Nota", back_populates="materia")

class Curso(db.Model):
    __tablename__ = "curso"
    cod_curso = db.Column(db.String(20), primary_key=True)
    paralelo = db.Column(db.String(10), nullable=False)
    periodo = db.Column(db.String(20), nullable=False)

    inscripciones = db.relationship("Inscripcion", back_populates="curso")

class Inscripcion(db.Model):
    __tablename__ = "inscripcion"
    id = db.Column(db.Integer, primary_key=True)
    ci_est = db.Column(db.String(20), db.ForeignKey("estudiante.ci"))
    cod_curso = db.Column(db.String(20), db.ForeignKey("curso.cod_curso"))
    fecha = db.Column(db.Date, default=datetime.utcnow)

    estudiante = db.relationship("Estudiante", back_populates="inscripciones")
    curso = db.relationship("Curso", back_populates="inscripciones")

class Nota(db.Model):
    __tablename__ = "nota"
    id = db.Column(db.Integer, primary_key=True)
    ci_est = db.Column(db.String(20), db.ForeignKey("estudiante.ci"))
    cod_materia = db.Column(db.String(20), db.ForeignKey("materia.cod_materia"))
    bimestre = db.Column(db.String(10), nullable=False)
    nota = db.Column(db.Float, nullable=False)
    fecha = db.Column(db.Date, default=datetime.utcnow)

    estudiante = db.relationship("Estudiante", back_populates="notas")
    materia = db.relationship("Materia", back_populates="notas")

class Asignacion(db.Model):
    __tablename__ = "asignacion"
    id = db.Column(db.Integer, primary_key=True)
    ci_doc = db.Column(db.String(20), db.ForeignKey("docente.ci"))
    cod_materia = db.Column(db.String(20), db.ForeignKey("materia.cod_materia"))
    periodo = db.Column(db.String(20), nullable=False)

    docente = db.relationship("Docente", back_populates="asignaciones")
    materia = db.relationship("Materia", back_populates="asignaciones")

class Usuario(db.Model):
    __tablename__ = "usuario"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)  # Para prototipo: texto plano
    rol = db.Column(db.String(20), nullable=False)  # admin, docente, estudiante
    ci_est = db.Column(db.String(20), db.ForeignKey("estudiante.ci"))
    ci_doc = db.Column(db.String(20), db.ForeignKey("docente.ci"))

# --------------------------
# FUNCIONES AUXILIARES
# --------------------------

def login_required(roles=None):
    """Decorador para restringir acceso según rol."""
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))
            if roles is not None:
                rol_usuario = session.get("rol")
                if rol_usuario not in roles:
                    flash("No tiene permisos para acceder a esta sección.", "warning")
                    return redirect(url_for("index"))
            return view(*args, **kwargs)
        return wrapped_view
    return decorator

# --------------------------
# RUTAS PRINCIPALES
# --------------------------

@app.route("/")
def index():
    if "user_id" in session:
        rol = session.get("rol")
        if rol == "admin":
            return redirect(url_for("admin_dashboard"))
        elif rol == "docente":
            return redirect(url_for("docente_dashboard"))
        elif rol == "estudiante":
            return redirect(url_for("estudiante_dashboard"))
    return render_template("bigwing_home.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = Usuario.query.filter_by(username=username, password=password).first()
        if user:
            session["user_id"] = user.id
            session["username"] = user.username
            session["rol"] = user.rol
            flash("Ingreso exitoso.", "success")
            return redirect(url_for("index"))
        else:
            flash("Usuario o contraseña incorrectos.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("login"))

# --------------------------
# DASHBOARDS
# --------------------------

@app.route("/admin/dashboard")
@login_required(roles=["admin"])
def admin_dashboard():
    total_est = Estudiante.query.count()
    total_doc = Docente.query.count()
    total_mat = Materia.query.count()
    total_insc = Inscripcion.query.count()
    return render_template(
        "admin_dashboard.html",
        total_est=total_est,
        total_doc=total_doc,
        total_mat=total_mat,
        total_insc=total_insc,
    )

@app.route("/docente/dashboard")
@login_required(roles=["docente"])
def docente_dashboard():
    usuario_id = session.get("user_id")
    usuario = Usuario.query.get(usuario_id)
    asignaciones = []
    if usuario and usuario.ci_doc:
        asignaciones = Asignacion.query.filter_by(ci_doc=usuario.ci_doc).all()
    return render_template("docente_dashboard.html", asignaciones=asignaciones)

@app.route("/estudiante/dashboard")
@login_required(roles=["estudiante"])
def estudiante_dashboard():
    usuario_id = session.get("user_id")
    usuario = Usuario.query.get(usuario_id)
    inscripciones = []
    notas = []
    if usuario and usuario.ci_est:
        inscripciones = Inscripcion.query.filter_by(ci_est=usuario.ci_est).all()
        notas = Nota.query.filter_by(ci_est=usuario.ci_est).all()
    return render_template("estudiante_dashboard.html", inscripciones=inscripciones, notas=notas)

# --------------------------
# GESTIÓN DE ESTUDIANTES (ADMIN)
# --------------------------

@app.route("/admin/estudiantes")
@login_required(roles=["admin"])
def lista_estudiantes():
    estudiantes = Estudiante.query.all()
    return render_template("estudiantes_lista.html", estudiantes=estudiantes)

@app.route("/admin/estudiantes/nuevo", methods=["GET", "POST"])
@login_required(roles=["admin"])
def nuevo_estudiante():
    if request.method == "POST":
        ci = request.form.get("ci")
        nombre = request.form.get("nombre")
        email = request.form.get("email")
        telefono = request.form.get("telefono")
        direccion = request.form.get("direccion")
        if Estudiante.query.get(ci):
            flash("Ya existe un estudiante con ese CI.", "warning")
        else:
            est = Estudiante(ci=ci, nombre=nombre, email=email, telefono=telefono, direccion=direccion)
            db.session.add(est)
            db.session.commit()
            flash("Estudiante registrado correctamente.", "success")
            return redirect(url_for("lista_estudiantes"))
    return render_template("estudiante_form.html", accion="Nuevo")

@app.route("/admin/estudiantes/<ci>/editar", methods=["GET", "POST"])
@login_required(roles=["admin"])
def editar_estudiante(ci):
    est = Estudiante.query.get_or_404(ci)
    if request.method == "POST":
        est.nombre = request.form.get("nombre")
        est.email = request.form.get("email")
        est.telefono = request.form.get("telefono")
        est.direccion = request.form.get("direccion")
        db.session.commit()
        flash("Datos del estudiante actualizados.", "success")
        return redirect(url_for("lista_estudiantes"))
    return render_template("estudiante_form.html", accion="Editar", estudiante=est)

# --------------------------
# GESTIÓN DE DOCENTES Y MATERIAS (ADMIN)
# --------------------------

@app.route("/admin/docentes")
@login_required(roles=["admin"])
def lista_docentes():
    docentes = Docente.query.all()
    return render_template("docentes_lista.html", docentes=docentes)

@app.route("/admin/docentes/nuevo", methods=["GET", "POST"])
@login_required(roles=["admin"])
def nuevo_docente():
    if request.method == "POST":
        ci = request.form.get("ci")
        nombre = request.form.get("nombre")
        especialidad = request.form.get("especialidad")
        email = request.form.get("email")
        if Docente.query.get(ci):
            flash("Ya existe un docente con ese CI.", "warning")
        else:
            doc = Docente(ci=ci, nombre=nombre, especialidad=especialidad, email=email)
            db.session.add(doc)
            db.session.commit()
            flash("Docente registrado correctamente.", "success")
            return redirect(url_for("lista_docentes"))
    return render_template("docente_form.html", accion="Nuevo")

@app.route("/admin/materias")
@login_required(roles=["admin"])
def lista_materias():
    materias = Materia.query.all()
    return render_template("materias_lista.html", materias=materias)

@app.route("/admin/materias/nueva", methods=["GET", "POST"])
@login_required(roles=["admin"])
def nueva_materia():
    if request.method == "POST":
        cod = request.form.get("cod_materia")
        nombre = request.form.get("nombre")
        creditos = request.form.get("creditos") or 0
        if Materia.query.get(cod):
            flash("Ya existe una materia con ese código.", "warning")
        else:
            mat = Materia(cod_materia=cod, nombre=nombre, creditos=int(creditos))
            db.session.add(mat)
            db.session.commit()
            flash("Materia registrada correctamente.", "success")
            return redirect(url_for("lista_materias"))
    return render_template("materia_form.html", accion="Nueva")

# --------------------------
# CURSOS, INSCRIPCIONES Y NOTAS
# --------------------------

@app.route("/admin/cursos")
@login_required(roles=["admin"])
def lista_cursos():
    cursos = Curso.query.all()
    return render_template("cursos_lista.html", cursos=cursos)

@app.route("/admin/cursos/nuevo", methods=["GET", "POST"])
@login_required(roles=["admin"])
def nuevo_curso():
    if request.method == "POST":
        cod = request.form.get("cod_curso")
        paralelo = request.form.get("paralelo")
        periodo = request.form.get("periodo")
        if Curso.query.get(cod):
            flash("Ya existe un curso con ese código.", "warning")
        else:
            cur = Curso(cod_curso=cod, paralelo=paralelo, periodo=periodo)
            db.session.add(cur)
            db.session.commit()
            flash("Curso registrado correctamente.", "success")
            return redirect(url_for("lista_cursos"))
    return render_template("curso_form.html", accion="Nuevo")

@app.route("/admin/inscripciones", methods=["GET", "POST"])
@login_required(roles=["admin"])
def gestionar_inscripciones():
    estudiantes = Estudiante.query.all()
    cursos = Curso.query.all()
    if request.method == "POST":
        ci_est = request.form.get("ci_est")
        cod_curso = request.form.get("cod_curso")
        insc = Inscripcion(ci_est=ci_est, cod_curso=cod_curso)
        db.session.add(insc)
        db.session.commit()
        flash("Inscripción registrada correctamente.", "success")
        return redirect(url_for("gestionar_inscripciones"))
    inscripciones = Inscripcion.query.all()
    return render_template("inscripciones.html", estudiantes=estudiantes, cursos=cursos, inscripciones=inscripciones)

# Registro de notas por docente
@app.route("/docente/notas", methods=["GET", "POST"])
@login_required(roles=["docente"])
def registrar_notas():
    usuario = Usuario.query.get(session.get("user_id"))
    asignaciones = Asignacion.query.filter_by(ci_doc=usuario.ci_doc).all()
    materias_ids = [a.cod_materia for a in asignaciones]
    materias = Materia.query.filter(Materia.cod_materia.in_(materias_ids)).all()

    estudiantes = Estudiante.query.all()
    if request.method == "POST":
        ci_est = request.form.get("ci_est")
        cod_materia = request.form.get("cod_materia")
        bimestre = request.form.get("bimestre")
        nota_val = float(request.form.get("nota"))
        n = Nota(ci_est=ci_est, cod_materia=cod_materia, bimestre=bimestre, nota=nota_val)
        db.session.add(n)
        db.session.commit()
        flash("Nota registrada correctamente.", "success")
        return redirect(url_for("registrar_notas"))

    notas = Nota.query.order_by(Nota.fecha.desc()).limit(20).all()
    return render_template("notas_docente.html", materias=materias, estudiantes=estudiantes, notas=notas)

# Consultar notas estudiante
@app.route("/estudiante/notas")
@login_required(roles=["estudiante"])
def ver_notas_estudiante():
    usuario = Usuario.query.get(session.get("user_id"))
    notas = Nota.query.filter_by(ci_est=usuario.ci_est).all()
    return render_template("notas_estudiante.html", notas=notas)

# Reporte simple de rendimiento (admin)
@app.route("/admin/reportes/rendimiento")
@login_required(roles=["admin"])
def reporte_rendimiento():
    # Promedio general por estudiante
    resultados = (
        db.session.query(Estudiante, db.func.avg(Nota.nota).label("promedio"))
        .join(Nota, Nota.ci_est == Estudiante.ci)
        .group_by(Estudiante.ci)
        .all()
    )
    return render_template("reporte_rendimiento.html", resultados=resultados)

# --------------------------
# RUTA DE INICIALIZACIÓN (SOLO PARA PRUEBAS)
# --------------------------

@app.route("/initdb")
def initdb():
    """Inicializa la base de datos con datos de ejemplo.
    IMPORTANTE: Usar solo en desarrollo.
    """
    db.drop_all()
    db.create_all()

    # Crear estudiantes de ejemplo
    est1 = Estudiante(ci="123456", nombre="Ana Pérez", email="ana@example.com", telefono="78900001", direccion="Zona 1")
    est2 = Estudiante(ci="789012", nombre="Carlos López", email="carlos@example.com", telefono="78900002", direccion="Zona 2")

    # Docente de ejemplo
    doc1 = Docente(ci="555111", nombre="Lic. Juan Torres", especialidad="Matemática", email="juan@example.com")

    # Materias de ejemplo
    mat1 = Materia(cod_materia="MAT101", nombre="Matemática I", creditos=4)
    mat2 = Materia(cod_materia="INF101", nombre="Introducción a Sistemas", creditos=3)

    # Curso de ejemplo
    cur1 = Curso(cod_curso="CUR2025-1", paralelo="A", periodo="2025-I")

    # Asignación docente-materia
    asig1 = Asignacion(ci_doc=doc1.ci, cod_materia=mat1.cod_materia, periodo="2025-I")

    # Usuarios
    admin = Usuario(username="admin", password="admin", rol="admin")
    u_doc = Usuario(username="docente", password="docente", rol="docente", ci_doc=doc1.ci)
    u_est1 = Usuario(username="ana", password="ana", rol="estudiante", ci_est=est1.ci)

    db.session.add_all([est1, est2, doc1, mat1, mat2, cur1, asig1, admin, u_doc, u_est1])
    db.session.commit()
    return "Base de datos inicializada con datos de ejemplo."

# --------------------------
# PUNTO DE ENTRADA
# --------------------------

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
