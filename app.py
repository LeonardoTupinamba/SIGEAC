"""
app.py
------
Aplicação web (Flask) de CONSULTA de alunos matriculados na base escola_db
(estrutura real, já existente no MySQL do grupo):

    professores(id_professor, nome, email, area)
    cursos(id_curso, nome, carga_horaria, area)
    turmas(id_turma, id_curso, id_professor, nome_turma, turno, periodo, capacidade)
    alunos(id_aluno, nome, email, data_nascimento, cidade)
    matriculas(id_matricula, id_aluno, id_turma, data_matricula, status)
    notas(id_nota, id_matricula, nota1, nota2, nota3, media)

Cada linha exibida na tela representa uma MATRÍCULA (aluno + turma), pois um
mesmo aluno pode estar matriculado em mais de uma turma. O filtro "matrícula"
usa matriculas.id_matricula, já que esse é o identificador de matrícula no
modelo (o aluno em si não tem um campo de código de matrícula separado).

Não realiza cadastro nem edição — apenas leitura (SELECT) dos dados já
existentes no banco.

Como rodar:
    pip install -r requirements.txt
    export DATABASE_URL="mysql+pymysql://usuario:senha@localhost/escola_db"
    python app.py
    Acesse http://127.0.0.1:5000

Se DATABASE_URL não for definida, a aplicação tenta usar um SQLite local
(escola_db.sqlite3) apenas como fallback de desenvolvimento.
"""

import os
from pathlib import Path
from urllib.parse import quote_plus
from flask import Flask, render_template, request
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__)

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "escola_db.sqlite3")


def load_environment_from_file():
    base_path = Path(__file__).resolve().parent
    config_candidates = [base_path / ".env", base_path / ".env.example"]

    for env_path in config_candidates:
        if not env_path.exists():
            continue

        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"\'')
            if not key or not value:
                continue

            # Prioriza arquivo local para DB_* e DATABASE_URL, evitando conflito
            # com variáveis antigas da sessão do terminal.
            if key.startswith("DB_") or key == "DATABASE_URL":
                os.environ[key] = value
                continue

            if key not in os.environ:
                os.environ[key] = value

        # .env tem precedência; se ele existir, não precisa ler fallback.
        if env_path.name == ".env":
            return


load_environment_from_file()


def build_database_url():
    configured_url = os.environ.get("DATABASE_URL")
    if configured_url:
        return configured_url

    if any(os.environ.get(name) for name in ("DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD", "DB_NAME")):
        host = os.environ.get("DB_HOST", "localhost")
        port = os.environ.get("DB_PORT", "3306")
        user = os.environ.get("DB_USER", "root")
        password = os.environ.get("DB_PASSWORD", "")
        database = os.environ.get("DB_NAME", "escola_db")
        return (
            f"mysql+pymysql://{quote_plus(user)}:{quote_plus(password)}@{host}:{port}/{database}"
        )

    return f"sqlite:///{DB_FILE}"


DATABASE_URL = build_database_url()
engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)

if DATABASE_URL.startswith("mysql"):
    print("Conectando ao MySQL usando DATABASE_URL/DB_* configurados.")
else:
    print("Usando SQLite local como fallback de desenvolvimento.")


def initialize_database():
    if not DATABASE_URL.startswith("sqlite"):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
        except SQLAlchemyError as exc:
            print(f"Aviso: não foi possível conectar ao MySQL configurado: {exc}")
        return

    statements = [
            """
            CREATE TABLE IF NOT EXISTS professores (
                id_professor INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT,
                area TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS cursos (
                id_curso INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                carga_horaria INTEGER,
                area TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS turmas (
                id_turma INTEGER PRIMARY KEY AUTOINCREMENT,
                id_curso INTEGER NOT NULL,
                id_professor INTEGER NOT NULL,
                nome_turma TEXT NOT NULL,
                turno TEXT,
                periodo TEXT,
                capacidade INTEGER,
                FOREIGN KEY (id_curso) REFERENCES cursos (id_curso),
                FOREIGN KEY (id_professor) REFERENCES professores (id_professor)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS alunos (
                id_aluno INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT,
                data_nascimento TEXT,
                cidade TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS matriculas (
                id_matricula INTEGER PRIMARY KEY AUTOINCREMENT,
                id_aluno INTEGER NOT NULL,
                id_turma INTEGER NOT NULL,
                data_matricula TEXT,
                status TEXT,
                FOREIGN KEY (id_aluno) REFERENCES alunos (id_aluno),
                FOREIGN KEY (id_turma) REFERENCES turmas (id_turma)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS notas (
                id_nota INTEGER PRIMARY KEY AUTOINCREMENT,
                id_matricula INTEGER NOT NULL,
                nota1 REAL,
                nota2 REAL,
                nota3 REAL,
                media REAL,
                FOREIGN KEY (id_matricula) REFERENCES matriculas (id_matricula)
            )
            """,
        ]

    try:
        with engine.begin() as conn:
            for statement in statements:
                conn.execute(text(statement))

            if conn.execute(text("SELECT COUNT(*) FROM matriculas")).scalar_one() == 0:
                conn.execute(text("INSERT INTO professores (nome, email, area) VALUES ('Ana Silva', 'ana@email.com', 'Informática')"))
                conn.execute(text("INSERT INTO professores (nome, email, area) VALUES ('Bruno Costa', 'bruno@email.com', 'Administração')"))
                conn.execute(text("INSERT INTO cursos (nome, carga_horaria, area) VALUES ('Informática', 80, 'Tecnologia')"))
                conn.execute(text("INSERT INTO cursos (nome, carga_horaria, area) VALUES ('Administração', 60, 'Gestão')"))
                conn.execute(text("INSERT INTO turmas (id_curso, id_professor, nome_turma, turno, periodo, capacidade) VALUES (1, 1, 'Info A', 'Manhã', '2026/1', 30)"))
                conn.execute(text("INSERT INTO turmas (id_curso, id_professor, nome_turma, turno, periodo, capacidade) VALUES (2, 2, 'Adm B', 'Noite', '2026/1', 25)"))
                conn.execute(text("INSERT INTO alunos (nome, email, data_nascimento, cidade) VALUES ('Carla Mendes', 'carla@email.com', '2001-04-10', 'São Paulo')"))
                conn.execute(text("INSERT INTO alunos (nome, email, data_nascimento, cidade) VALUES ('Diego Lima', 'diego@email.com', '2002-01-20', 'Campinas')"))
                conn.execute(text("INSERT INTO matriculas (id_aluno, id_turma, data_matricula, status) VALUES (1, 1, '2026-02-01', 'Ativa')"))
                conn.execute(text("INSERT INTO matriculas (id_aluno, id_turma, data_matricula, status) VALUES (2, 2, '2026-02-05', 'Ativa')"))
                conn.execute(text("INSERT INTO notas (id_matricula, nota1, nota2, nota3, media) VALUES (1, 8.5, 7.5, 9.0, 8.3)"))
                conn.execute(text("INSERT INTO notas (id_matricula, nota1, nota2, nota3, media) VALUES (2, 6.0, 7.0, 8.0, 7.0)"))
    except SQLAlchemyError as exc:
        print(f"Aviso: não foi possível inicializar o schema do banco: {exc}")


initialize_database()

ORDER_OPTIONS = {
    "nome": ("Nome (A-Z)", "a.nome ASC"),
    "turma": ("Turma", "t.nome_turma ASC, a.nome ASC"),
    "media_desc": ("Média (maior primeiro)", "media_final DESC"),
    "media_asc": ("Média (menor primeiro)", "media_final ASC"),
}

VIEW_OPTIONS = {"cards", "list", "both"}


@app.route("/")
def index():
    nome = request.args.get("nome", "").strip()
    matricula = request.args.get("matricula", "").strip()
    email = request.args.get("email", "").strip()
    turma_id = request.args.get("turma_id", "").strip()
    ordenar = request.args.get("ordenar", "nome")
    view_mode = request.args.get("view", "both").strip().lower()
    if ordenar not in ORDER_OPTIONS:
        ordenar = "nome"
    if view_mode not in VIEW_OPTIONS:
        view_mode = "both"

    show_cards = view_mode in {"cards", "both"}
    show_list = view_mode in {"list", "both"}

    query = """
        SELECT m.id_matricula, m.data_matricula, m.status,
               a.id_aluno, a.nome, a.email, a.cidade,
               t.id_turma, t.nome_turma, t.turno, t.periodo,
               c.nome AS nome_curso,
               p.nome AS nome_professor,
               n.nota1, n.nota2, n.nota3,
               n.media AS media_final
        FROM matriculas m
        JOIN alunos a   ON m.id_aluno = a.id_aluno
        JOIN turmas t   ON m.id_turma = t.id_turma
        JOIN cursos c   ON t.id_curso = c.id_curso
        JOIN professores p ON t.id_professor = p.id_professor
        LEFT JOIN notas n ON n.id_matricula = m.id_matricula
        WHERE 1 = 1
    """
    params = {}

    if nome:
        query += " AND a.nome LIKE :nome"
        params["nome"] = f"%{nome}%"
    if matricula:
        query += " AND CAST(m.id_matricula AS CHAR) LIKE :matricula"
        params["matricula"] = f"%{matricula}%"
    if email:
        query += " AND a.email LIKE :email"
        params["email"] = f"%{email}%"
    if turma_id:
        query += " AND t.id_turma = :turma_id"
        params["turma_id"] = turma_id

    query += f" ORDER BY {ORDER_OPTIONS[ordenar][1]}"

    try:
        with engine.connect() as conn:
            matriculas = conn.execute(text(query), params).mappings().all()
            turmas = conn.execute(
                text("""
                    SELECT t.id_turma, t.nome_turma, t.turno, c.nome AS nome_curso
                    FROM turmas t
                    JOIN cursos c ON t.id_curso = c.id_curso
                    ORDER BY t.nome_turma
                """)
            ).mappings().all()
    except SQLAlchemyError as exc:
        return render_template(
            "index.html",
            matriculas=[],
            turmas=[],
            order_options=ORDER_OPTIONS,
            view_mode=view_mode,
            show_cards=show_cards,
            show_list=show_list,
            filtros={
                "nome": nome,
                "matricula": matricula,
                "email": email,
                "turma_id": turma_id,
                "ordenar": ordenar,
                "view": view_mode,
            },
            total=0,
            error_message=(
                "Não foi possível consultar o banco de dados. "
                f"Verifique a conexão MySQL e as variáveis DATABASE_URL/DB_*: {exc}"
            ),
        ), 503

    return render_template(
        "index.html",
        matriculas=matriculas,
        turmas=turmas,
        order_options=ORDER_OPTIONS,
        view_mode=view_mode,
        show_cards=show_cards,
        show_list=show_list,
        filtros={
            "nome": nome,
            "matricula": matricula,
            "email": email,
            "turma_id": turma_id,
            "ordenar": ordenar,
            "view": view_mode,
        },
        total=len(matriculas),
    )


if __name__ == "__main__":
    if not os.path.exists(DB_FILE) and DATABASE_URL.startswith("sqlite"):
        print("Aviso: nenhuma DATABASE_URL definida e nenhum SQLite local encontrado.")
        print('Configure: export DATABASE_URL="mysql+pymysql://usuario:senha@localhost/escola_db"')
    app.run(debug=True)