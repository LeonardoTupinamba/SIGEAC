# Consulta de Alunos — escola_db (MySQL)

Aplicação web (Python/Flask) de **consulta** aos alunos matriculados,
conectada diretamente ao banco `escola_db` que o grupo já criou no MySQL.
Não há cadastro nem edição — apenas leitura (SELECT) dos dados existentes.

## Estrutura real do banco (a que já existe no MySQL do grupo)

```
professores(id_professor, nome, email, area)
cursos(id_curso, nome, carga_horaria, area)
turmas(id_turma, id_curso, id_professor, nome_turma, turno, periodo, capacidade)
alunos(id_aluno, nome, email, data_nascimento, cidade)
matriculas(id_matricula, id_aluno, id_turma, data_matricula, status)
notas(id_nota, id_matricula, nota1, nota2, nota3, media)
```

Ver `der_diagrama.png` para o diagrama pronto pra apresentação.

**Importante:** cada linha exibida na tela representa uma **matrícula**
(um aluno numa turma específica), não um aluno isolado — porque no modelo
de vocês um mesmo aluno pode estar matriculado em mais de uma turma. O
filtro "Matrícula" da tela usa `matriculas.id_matricula`, já que não existe
um código de matrícula separado na tabela `alunos`.

## Como conectar no seu MySQL

1. Instale as dependências (inclui o driver do MySQL):

   ```bash
   pip install -r requirements.txt
   ```

2. Defina a conexão do MySQL (opção recomendada com arquivo local):

   Copie o arquivo `.env.example` para `.env` e preencha as credenciais reais:

   ```bash
   cp .env.example .env
   ```

   No Windows (PowerShell), você pode criar o arquivo com:

   ```powershell
   Copy-Item .env.example .env
   ```

   Depois edite `.env` com seus dados:

   ```env
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_USER=SEU_USUARIO
   DB_PASSWORD=SUA_SENHA
   DB_NAME=escola_db
   ```

   Se o arquivo `.env` não existir, a aplicação usa `.env.example` como fallback.
   Os valores de `DB_*`/`DATABASE_URL` do arquivo local têm precedência para
   evitar conflito com variáveis antigas da sessão do terminal.

   Alternativamente, você pode definir variáveis de ambiente diretamente no terminal:

   **Linux/Mac:**

   ```bash
   export DATABASE_URL="mysql+pymysql://SEU_USUARIO:SUA_SENHA@localhost/escola_db"
   ```

   **Windows (PowerShell):**

   ```powershell
   $env:DATABASE_URL="mysql+pymysql://SEU_USUARIO:SUA_SENHA@localhost/escola_db"
   ```

   **Windows (cmd):**

   ```cmd
   set DATABASE_URL=mysql+pymysql://SEU_USUARIO:SUA_SENHA@localhost/escola_db
   ```

   Troque `SEU_USUARIO` e `SUA_SENHA` pelas credenciais reais do seu MySQL
   (as mesmas que você usa pra abrir o MySQL Workbench ou `mysql -u ... -p`).
   Se o MySQL estiver rodando em outra porta que não a padrão (3306), use
   `@localhost:PORTA/escola_db`.

3. Rode a aplicação:

   ```bash
   python app.py
   ```

4. Acesse **http://127.0.0.1:5000**

Como a variável `DATABASE_URL` só vale para aquela sessão do terminal,
você precisa defini-la de novo toda vez que abrir um terminal novo antes
de rodar `python app.py` (ou pode salvá-la permanentemente nas variáveis
de ambiente do sistema, se preferir).

## O que a tela mostra e permite

Para cada matrícula: nome do aluno, e-mail, cidade, turma, turno, período,
curso, professor responsável, data de matrícula, status, as 3 notas
lançadas e a média final (já vem calculada na tabela `notas`).

Filtros disponíveis:

- Nome do aluno
- Matrícula (id_matricula)
- E-mail
- Turma
- Ordenação por nome, turma ou média (maior/menor)

Destaque visual: verde = média ≥ 6 (aprovado), vermelho = abaixo da média,
cinza = matrícula sem notas lançadas ainda.

## Estrutura de arquivos

```
escola_web/
├── app.py                          # aplicação Flask (rotas, filtros, ordenação)
├── requirements.txt
├── der_diagrama.svg/.png           # DER pronto pra apresentação
├── database/                       # pasta reservada para scripts/documentação
├── templates/
│   ├── base.html
│   └── index.html
└── static/
    └── style.css
```

## Se der erro de conexão

- `Can't connect to MySQL server`: confirme que o serviço do MySQL está
  rodando na sua máquina.
- `Access denied for user`: usuário/senha errados no `DATABASE_URL`.
- `Unknown database 'escola_db'`: o nome do banco no MySQL é diferente de
  `escola_db` — ajuste o final da `DATABASE_URL` para o nome correto.
- `ModuleNotFoundError: No module named 'pymysql'`: rode de novo
  `pip install -r requirements.txt` (o driver `PyMySQL` está incluído nele).

## Para a apresentação (07/07)

1. Problema de negócio e objetivo do produto.
2. DER (`der_diagrama.png`) explicando as 6 tabelas e os relacionamentos
   (professores/cursos → turmas → matrículas ← alunos, e matrículas → notas).
3. Demonstração ao vivo: listar tudo, filtrar por turma, buscar por nome,
   por matrícula, por e-mail, ordenar por média.
4. Destaque visual de aprovado/abaixo da média.
5. Divisão de responsabilidades da equipe (preencher com os nomes de vocês).
