import importlib
import os
import sys
import tempfile
import unittest


class AppIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test_escola.db")
        self.original_database_url = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = f"sqlite:///{self.db_path}"
        sys.modules.pop("app", None)
        self.app_module = importlib.import_module("app")
        self.client = self.app_module.app.test_client()

    def tearDown(self):
        sys.modules.pop("app", None)
        try:
            import sqlite3
            conn = sqlite3.connect(self.db_path)
            conn.close()
        except Exception:
            pass
        if self.original_database_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = self.original_database_url
        self.temp_dir.cleanup()

    def test_home_page_renders_with_fallback_sqlite_schema(self):
        import sqlite3

        conn = sqlite3.connect(self.db_path)
        conn.execute("CREATE TABLE turmas (id_turma INTEGER PRIMARY KEY, nome_turma TEXT, turno TEXT, periodo TEXT, id_curso INTEGER, id_professor INTEGER)")
        conn.execute("CREATE TABLE cursos (id_curso INTEGER PRIMARY KEY, nome TEXT)")
        conn.execute("CREATE TABLE professores (id_professor INTEGER PRIMARY KEY, nome TEXT)")
        conn.execute("CREATE TABLE alunos (id_aluno INTEGER PRIMARY KEY, nome TEXT, email TEXT, cidade TEXT)")
        conn.execute("CREATE TABLE matriculas (id_matricula INTEGER PRIMARY KEY, id_aluno INTEGER, id_turma INTEGER, data_matricula TEXT, status TEXT)")
        conn.execute("CREATE TABLE notas (id_nota INTEGER PRIMARY KEY, id_matricula INTEGER, nota1 REAL, nota2 REAL, nota3 REAL, media REAL)")
        conn.commit()
        conn.close()

        response = self.client.get("/")
        body = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Consulta de Alunos", body)
        self.assertIn("Matrícula", body)


if __name__ == "__main__":
    unittest.main()
