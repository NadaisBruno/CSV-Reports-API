# CSV Reports API

Esta aplicação é uma REST API construída com FastAPI que permite criar, armazenar e gerir relatórios de análise 
de ficheiros CSV, com persistência de dados em SQLite.

## Funcionalidades

 - Criação de relatórios de análise a partir de ficheiros CSV
 - Persistência dos relatórios numa base de dados SQlite
 - Operações de criação, consulta e remoção de relatórios
 - Consulta de relatórios individuais
 - Remoção de relatórios por ID
 - Validação de dados e gestão de erros HTTP

## Endpoints

 - POST /summary - cria um relatório a partir de um ficheiro CSV e guarda-o na base de dados
 - GET /reports - lista todos os relatórios existentes
 - GET /reports/{id} - obtém um relatório específico através do seu ID
 - DELETE /reports/{id} - remove um relatório da base de dados
 - GET /health - verificação do estado da API

## Como usar

1 - Iniciar o servidor com o comando:

    uvicorn main:app --reload

2 - Abrir no navegador o endereço:

    http://127.0.0.1:8000/docs


## Tecnologias Utilizadas

    - Python >= 3.10
    - FastAPI
    - Pandas
    - SQLite3
    