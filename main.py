from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
from datetime import datetime
from io import StringIO
from database import criar_tabela
from database import inserir_report
from database import listar_reports
from database import buscar_reports_por_id
from database import apagar_relatorio_por_id

app = FastAPI()


async def ler_csv_para_df(file: UploadFile):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="O ficheiro tem de conter a extensão CSV")

    # Lemos o conteudo do ficheiro enviado pelo utilizador
    conteudo = await file.read()

    # convertemos bytes para ‘string’ porque o Pandas necessita de texto// 'errors' evita crashes com CSVs sujos
    csv_texto = conteudo.decode(encoding="utf-8", errors="ignore")

    try:  # criar um dataframe no Pandas
        df = pd.read_csv(StringIO(csv_texto), sep=None, engine="python")
        # Se o CSV foi lido corretamente, mas nao contem linhas de dados considero o ficheiro invalido
        # do ponto de vista da aplicação e lanço um erro controlado para informar o utilizador da API
        if df.empty:
            raise HTTPException(status_code=400, detail="O CSV não contem linhas de dados")
    # Qualquer erro ocorrido durante a leitura do CSV(formato invalido, separador incorreto, encoding estranho) é
    # tratado aqui. Devolvo uma mensagem generica para nao expor detalhes internos da aplicação
    except Exception:
        raise HTTPException(status_code=400, detail="Erro ao ler o CSV")

    return df


@app.get("/health")
def health():
    return {"status": "ok"}  # devolve um dicionário simples que depois o FastAPI transforma em JSON


# eventos de startup executam ações, neste caso cria a tabela
@app.on_event("startup")
def startup_event():
    criar_tabela()


#
@app.post("/summary")
async def summary(file: UploadFile = File(...)):
    df = await ler_csv_para_df(file)

    # calcular o numero de linhas e colunas
    rows, columns = df.shape

    # o primeiro sum() conta os valores em falta e o segundo sum() soma todas as colunas para obter o total de valores em falta no CSV
    valores_em_falta = int(df.isna().sum().sum())

    # percentagem de valores em falta
    percentagem_valores_em_falta = round((valores_em_falta / (rows * columns)) * 100, 2)

    formato = "%d-%m-%Y"
    data_hoje = datetime.now().strftime(formato)

    # chamamos a funcao inserir_report para guardar no SQLite o resumo da análise do CSV
    # os argumentos representam exatamente os dados que queremos persistir(file.filename, data, etc)
    # file.filename porque temos de passar so o nome do ficheiro e nao o objeto completo com o conteudo
    inserir_report(file.filename, data_hoje, rows, columns, valores_em_falta, percentagem_valores_em_falta)

    return {
        "file_name": file.filename,
        "data_hoje": data_hoje,
        "rows": rows,
        "columns": columns,
        "valores_em_falta": valores_em_falta,
        "percentagem_valores_em_falta": percentagem_valores_em_falta
    }


@app.get("/reports")
def reports():
    return listar_reports()  # devolve a lista inteira visao geral/historico de todos os relatorios


# aqui vamos buscar o ‘id’ de um relatorio apenas, atraves do seu report_id
@app.get("/reports/{report_id}")
def report_id(report_id):
    resultado = buscar_reports_por_id(report_id)

    # se não existir nenhum relatorio com esse ‘id’ devolve um erro HTTP 404(pedido válido, mas o recurso
    # não foi encontrado)
    if resultado is None:
        raise HTTPException(status_code=404, detail="Relatorio não encontrado")

    return resultado


@app.delete("/reports/{report_id}")
def apagar_id(report_id):
    relatorios_apagados = apagar_relatorio_por_id(report_id)

    if relatorios_apagados == 0:
        raise HTTPException(status_code=404, detail="Não existe nenhum relatório com esse id")

    return {"message": "Relatório removido com sucesso"}
