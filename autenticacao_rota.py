"""Módulo de Rotas de Autenticação e Gestão de Usuários.

Este arquivo define os endpoints responsáveis pelo cadastro de novos usuários,
autenticação (via JSON e formulário OAuth2/Swagger) e renovação de Tokens JWT.
"""

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from sqlalchemy.orm import Session

from dependencia import Pegar_sessao, verificar_token
from main import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    ALGORITHM,
    SECRET_KEY,
    bcrypt_context,
)
from modelo import Usuario
from schemas import LoginSchema, UsuarioSchema

# Roteador dedicado exclusivamente ao fluxo de autenticação
autenticacao_router = APIRouter(prefix="/autenticacao", tags=["Autenticação"])


def criar_token(id_usuario: int) -> str:
    """Gera um Token JWT assinado contendo o ID do usuário e tempo de expiração.

    Args:
        id_usuario (int): Identificador único do usuário cadastrado.

    Returns:
        str: String codificada do Token JWT.
    """
    tempo_expiracao = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {"sub": str(id_usuario), "exp": tempo_expiracao}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


@autenticacao_router.post("/criar_conta", status_code=status.HTTP_201_CREATED)
async def criar_conta(
    usuario_schema: UsuarioSchema, secao: Session = Depends(Pegar_sessao)
):
    """Cadastra um novo usuário no banco de dados SQLite.

    Valida se o e-mail informado já existe no sistema, gera o hash da senha
    usando o Bcrypt e persiste a nova conta na tabela.

    Args:
        usuario_schema (UsuarioSchema): Dados de cadastro do usuário.
        secao (Session): Sessão ativa do banco de dados (injetada via Pegar_sessao).

    Raises:
        HTTPException (400): Se o e-mail já estiver cadastrado no banco.

    Returns:
        dict: Dicionário contendo a mensagem de confirmação de cadastro.
    """
    usuario_existente = (
        secao.query(Usuario)
        .filter(Usuario.email == usuario_schema.email)
        .first()
    )
    if usuario_existente:
        raise HTTPException(
            status_code=400, detail="E-mail já cadastrado no sistema!"
        )

    senha_criptografada = bcrypt_context.hash(usuario_schema.senha)
    novo_usuario = Usuario(
        nome=usuario_schema.nome,
        email=usuario_schema.email,
        senha=senha_criptografada,
        ativo=usuario_schema.ativo,
        admin=usuario_schema.admin,
    )
    secao.add(novo_usuario)
    secao.commit()

    return {"mensagem": "Usuário criado com sucesso!"}


@autenticacao_router.post("/login")
async def login(
    login_schema: LoginSchema, secao: Session = Depends(Pegar_sessao)
):
    """Autentica o usuário via payload JSON e retorna um Token JWT ativo.

    Args:
        login_schema (LoginSchema): Dados de e-mail e senha enviados pelo cliente.
        secao (Session): Sessão ativa do banco de dados (injetada via Pegar_sessao).

    Raises:
        HTTPException (400): Se o e-mail não for encontrado ou a senha estiver incorreta.

    Returns:
        dict: Dicionário contendo o token de acesso (access_token) e o tipo (bearer).
    """
    usuario = (
        secao.query(Usuario).filter(Usuario.email == login_schema.email).first()
    )
    if not usuario or not bcrypt_context.verify(
        login_schema.senha, usuario.senha
    ):
        raise HTTPException(
            status_code=400, detail="E-mail ou senha incorretos!"
        )

    token = criar_token(usuario.id)
    return {"access_token": token, "token_type": "bearer"}


@autenticacao_router.post("/login-form")
async def login_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    secao: Session = Depends(Pegar_sessao),
):
    """Autentica o usuário no formato x-www-form-urlencoded (usado pelo Swagger UI).

    Args:
        form_data (OAuth2PasswordRequestForm): Formulário com username (email) e password.
        secao (Session): Sessão ativa do banco de dados (injetada via Pegar_sessao).

    Raises:
        HTTPException (400): Se as credenciais do formulário forem inválidas.

    Returns:
        dict: Dicionário contendo o token de acesso (access_token) e o tipo (bearer).
    """
    usuario = (
        secao.query(Usuario).filter(Usuario.email == form_data.username).first()
    )
    if not usuario or not bcrypt_context.verify(
        form_data.password, usuario.senha
    ):
        raise HTTPException(
            status_code=400, detail="E-mail ou senha incorretos!"
        )

    token = criar_token(usuario.id)
    return {"access_token": token, "token_type": "bearer"}


@autenticacao_router.get("/refresh")
async def refresh_token(usuario: Usuario = Depends(verificar_token)):
    """Gera um novo Token JWT para o usuário logado sem solicitar a senha novamente.

    Args:
        usuario (Usuario): Usuário autenticado recuperado via verificar_token.

    Returns:
        dict: Dicionário contendo o novo token de acesso gerado.
    """
    novo_token = criar_token(usuario.id)
    return {"access_token": novo_token, "token_type": "bearer"}