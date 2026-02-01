import sqlite3


def conectar_db():
    con = sqlite3.connect("reports.db")
    return con


def criar_tabela():
    with sqlite3.connect("reports.db") as con:
        cursor = con.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reports(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                created_at TEXT NOT NULL,
                rows INTEGER NOT NULL,
                columns INTEGER NOT NULL,
                missing_values INTEGER NOT NULL,
                missing_percentage REAL NOT NULL
        )
        """)
        con.commit()


def inserir_report(filename, created_at, rows, columns, missing_values, missing_percentage):
    with sqlite3.connect("reports.db") as con:
        cursor = con.cursor()
        cursor.execute(
            "INSERT INTO reports (filename, created_at, rows, columns, missing_values, missing_percentage) "
            "VALUES(?, ?, ?, ?, ?, ?)", (filename, created_at, rows, columns, missing_values, missing_percentage))
        con.commit()


def listar_reports():
    with sqlite3.connect("reports.db") as con:
        cursor = con.cursor()
        cursor.execute("""
        SELECT id, filename, created_at, rows, columns, missing_values, missing_percentage
        FROM reports
        ORDER BY rowid DESC
        """)
        linhas = cursor.fetchall()

        reports = []  # guardamos os valores numa lista vazia
        for linha in linhas:
            # converter resultados do SQLite(tuplos sem nomes de campos por isso usamos indices para aceder aos valores que estao no SELECT)
            # numa lista de dicionários para poder devolver os dados em formato JSON pela API
            relatorio = {
                "id": linha[0],
                "filename": linha[1],
                "created_at": linha[2],
                "rows": linha[3],
                "columns": linha[4],
                "missing_values": linha[5],
                "missing_percentage": linha[6]
            }
            reports.append(relatorio)
        return reports


def buscar_reports_por_id(report_id):
    with sqlite3.connect("reports.db") as con:
        cursor = con.cursor()
        cursor.execute("SELECT id, filename, created_at, rows, columns, missing_values, missing_percentage"
                       " FROM reports WHERE id = ?", (report_id,))
        linha = cursor.fetchone()
        if linha is None:
            return None

        relatorio = {
            "id": linha[0],
            "filename": linha[1],
            "created_at": linha[2],
            "rows": linha[3],
            "columns": linha[4],
            "missing_values": linha[5],
            "missing_percentage": linha[6]
        }
        return relatorio


def apagar_relatorio_por_id(report_id):
    with sqlite3.connect("reports.db") as con:
        cursor = con.cursor()
        cursor.execute("DELETE FROM reports WHERE id = ?", (report_id,))
        con.commit()
        # rowcount permite saber se o DELETE apagou algum relatorio(0 = nao existia, 1 = apagado)
        # este valor é usado pelo endpoint para decidir se devolve 404 ou sucesso
        return cursor.rowcount

