"""Módulo de Schemas de Validação e Serialização de Dados (Pydantic v2).

Este arquivo define os contratos de dados da API. Ele garante que os dados
enviados nas requisições HTTP (payloads) estejam no formato correto e 
formata as respostas JSON enviadas de volta ao cliente.
""" 

from pydantic import BaseModel, ConfigDict
from typing import List

class UsuarioSchema(BaseModel):
    """
    Schema para validação no cadastro de novos usuários (`/criar_conta`).

    Atributos:
        nome (str): Nome completo do usuário.
        email (str): E-mail de cadastro.
        senha (str): Senha em texto puro (será criptografada na rota).
        ativo (bool | None): Status da conta (padrão: True).
        admin (bool | None): Define se o usuário é administrador (padrão: False).
    """

    nome: str
    email: str
    senha: str
    # Sintaxe moderna do Python 3.10+ (substitui Optional[bool])
    ativo: bool | None = True
    admin: bool | None = False

    # Configuração moderna do Pydantic v2 para compatibilidade com SQLAlchemy
    # Permite a conversão automática entre modelos do SQLAlchemy e o Pydantic
    model_config = ConfigDict(from_attributes=True)


class PedidoSchema(BaseModel):
    """
    Schema para criação de um novo pedido vazio (`/pedidos/pedido`).

    Atributos:
        id_usuario (int): ID do usuário proprietário do pedido.
    """
    

    id_usuario: int

    # Permite a conversão automática entre modelos do SQLAlchemy e o Pydantic
    model_config = ConfigDict(from_attributes=True)


class LoginSchema(BaseModel):
    """
    Schema para recepção de dados no login via JSON (`/login`).

    Atributos:
        email (str): E-mail do usuário.
        senha (str): Senha para validação do hash.
    """

    email: str
    senha: str

    # Permite a conversão automática entre modelos do SQLAlchemy e o Pydantic
    model_config = ConfigDict(from_attributes=True)


class ItemPedidoSchemas(BaseModel):
    """
    Schema para adição de itens ao carrinho (`/adicionar-item/{id_pedido}`).

    Atributos:
        quantidade (int): Número de unidades solicitadas.
        sabor (str): Descrição/sabor do produto.
        tamanho (str): Tamanho especificado (ex: 'familia').
        preco_unitario (float): Preço de uma unidade do produto.
    """
    quantidade : int
    sabor : str
    tamanho : str
    preco_unitario : float

    # Permite a conversão automática entre modelos do SQLAlchemy e o Pydantic
    model_config = ConfigDict(from_attributes=True)


class ResponsePedidoSchema(BaseModel):
    """
    Schema para formatação de saída ao listar pedidos (`/listar/pedidos-usuario`).

    Atributos:
        id (int): Identificador do pedido.
        status (str): Estado atual ('pendente', 'FINALIZADO', 'CANCELADO').
        preco (float): Valor total recalculado.
        itens (List[ItemPedidoSchemas]): Lista contendo todos os itens pertencentes ao pedido.
    """

    id : int
    status: str 
    preco: float 
    itens: List[ItemPedidoSchemas]

    # Permite a conversão automática entre modelos do SQLAlchemy e o Pydantic
    model_config = ConfigDict(from_attributes=True)