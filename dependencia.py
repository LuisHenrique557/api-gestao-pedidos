"""
Módulo de Injeção de Dependências e Segurança.

Este arquivo centraliza o gerenciamento de sessões com o banco de dados SQLite
e a validação de autenticação baseada em Tokens JWT para proteger as rotas da API.
"""


from fastapi import Depends, HTTPException
from main import SECRET_KEY, ALGORITHM, oauth2_schema
from modelo import db
from sqlalchemy.orm import sessionmaker, Session
from modelo import Usuario
from jose import jwt, JWTError



def Pegar_sessao():
    """
    Gera uma sessão temporária de banco de dados para cada requisição HTTP.

    Utiliza o comando 'yield' para manter a conexão aberta enquanto a rota
    estiver em execução e garante o fechamento seguro da sessão no bloco 'finally'.

    Yields:
        Session: Objeto de sessão ativo do SQLAlchemy para operações no SQLite.
    """
    try:
        Secao = sessionmaker(bind=db) #iniciar seção
        secao = Secao()
        yield secao
    finally:
        secao.close()

def verificar_token(token:str= Depends(oauth2_schema),  secao: Session = Depends(Pegar_sessao)):
    """
    Intercepta a requisição, valida o Token JWT e recupera o usuário autenticado.

    Args:
        token (str): Token JWT extraído do cabeçalho 'Authorization: Bearer <token>'.
        secao (Session): Sessão ativa com o banco de dados obtida via Pegar_sessao.

    Raises:
        HTTPException (401): Se o token for inválido, expirado ou se o usuário
            associado não for encontrado no banco de dados.

    Returns:
        Usuario: Instância da classe Usuario correspondente ao token validado.
    """
    try:
        dic_infor = jwt.decode(token, SECRET_KEY, ALGORITHM)
        id_usuario = int(dic_infor.get("sub" ))

    except JWTError:
        raise HTTPException(status_code=401, detail="Aesso negado! verifique a validade do token")
    #vereficar se o token é valido 
    #extrair o ID do usuario do token
    usuario = secao.query(Usuario).filter(Usuario.id == id_usuario).first()
    if not usuario:
        raise HTTPException(status_code=401, detail="Acesso invalido!")
    return usuario 