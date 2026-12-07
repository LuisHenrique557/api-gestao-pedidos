"""Módulo Principal e Ponto de Entrada da Aplicação FastAPI.

Este arquivo é responsável por carregar as variáveis de ambiente (.env),
configurar o contexto de criptografia (Bcrypt), definir o esquema de segurança
OAuth2/JWT, instanciar a aplicação FastAPI com documentação OpenAPI e registrar
os roteadores modulares.
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI, status
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext

# 1. Carrega as variáveis do arquivo .env para a memória
load_dotenv()

# 2. Configurações de Segurança (com valores padrão/fallback caso o .env falhe)
SECRET_KEY = os.getenv("SECRET_KEY", "chave_secreta_padrao_desenvolvimento")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

try:
    ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )
except (ValueError, TypeError):
    ACCESS_TOKEN_EXPIRE_MINUTES = 30

# 3. Gerenciamento de Senhas (Bcrypt) e Esquema de Segurança OAuth2
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_schema = OAuth2PasswordBearer(tokenUrl="/autenticacao/login-form")

# 4. Organização dos grupos de rotas no Swagger UI (/docs)
tags_metadata = [
    {
        "name": "Autenticação",
        "description": "Endpoints para criação de contas, autenticação de usuários e emissão/renovação de Tokens JWT.",
    },
    {
        "name": "pedidos",
        "description": "Gerenciamento de comanda, adição e remoção de itens, cálculo de preços e fluxo de status dos pedidos.",
    },
]

# 5. Instância principal da API com documentação OpenAPI customizada
app = FastAPI(
    title="API de Gestão de Pedidos e Pizzaria",
    description="""
    ## API de Gestão de Pedidos

    Esta API permite gerenciar o ciclo de vida completo de pedidos:
    * **Autenticação**: Cadastro, login via JSON/Formulário e renovação de token.
    * **Pedidos**: Criação de comanda, adição/remoção de itens com recálculo automático e controle de acesso por perfil (Usuário x Admin).
    """,
    version="1.0.0",
    openapi_tags=tags_metadata,
)

# 6. Importação das rotas mantida AQUI para evitar erro de Importação Circular (Circular Import)
from autenticacao_rota import autenticacao_router
from ordens_rota import ordens_router

app.include_router(autenticacao_router)
app.include_router(ordens_router)


@app.get("/", status_code=status.HTTP_200_OK, tags=["Saúde do Sistema"])
async def rota_raiz():
    """Confirma o funcionamento básico da API (Health Check).

    Returns:
        dict: Dicionário contendo a mensagem de confirmação do estado da aplicação.
    """
    return {"mensagem": "API de Gestão de Pedidos rodando com sucesso!"}