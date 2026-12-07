"""Módulo de Mapeamento Objeto-Relacional (ORM) da Aplicação.

Este arquivo define as tabelas do banco de dados SQLite usando o SQLAlchemy,
transformando classes Python nas tabelas 'usuarios', 'pedidos' e 'itens_pedido'.
"""


from sqlalchemy import create_engine, Column, String, Integer, Boolean, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy_utils.types import ChoiceType

#cria a conecção com o banco de dados
db = create_engine("sqlite:///database.db")


#cria a base de dados usada pelo SQLAlchemy para reconhecer nossas tabelas
Base = declarative_base()

# cria as classes/tabelas do banco de dados
#usuarios
class Usuario(Base):
    """Representa a tabela 'usuarios' no banco de dados.

    Atributos:
        id (int): Chave primária autoincrementada do usuário.
        nome (str): Nome completo.
        email (str): E-mail único para login.
        senha (str): Hash criptografado da senha (gerado pelo Bcrypt).
        ativo (bool): Status da conta (padrão: True).
        admin (bool): Privilégio administrativo (padrão: False).
    """

    __tablename__ = "usuarios"
    id = Column("id",Integer, primary_key=True, autoincrement=True)
    nome = Column("nome", String)
    email = Column("email", String, nullable=False)
    senha = Column("senha", String)
    ativo = Column("ativo", Boolean)
    admin = Column("admin", Boolean, default=False)

    def __init__(self, nome, email, senha, ativo=True, admin=False):
        """Inicializa uma nova instância da classe Usuario.

        Args:
            nome (str): Nome do usuário.
            email (str): E-mail do usuário.
            senha (str): Hash criptografado da senha.
            ativo (bool, optional): Status de atividade da conta. Padrão: True.
            admin (bool, optional): Permissão de administrador. Padrão: False.
        """

        self.nome = nome
        self.email= email
        self.senha = senha
        self.ativo = ativo
        self.admin = admin

#pedidos
class Pedido(Base):
    """Representa a tabela 'pedidos' no banco de dados.

    Atributos:
        id (int): Chave primária autoincrementada do pedido.
        status (str): Estado atual do pedido ('pendente', 'CANCELADO', 'FINALIZADO').
        usuario (int): ID do usuário dono do pedido (chave estrangeira).
        preco (float): Valor total calculado dos itens.
        itens (list[ItemPedido]): Lista virtual com todos os itens associados a este pedido.
    """

    __tablename__ = "pedidos"

    #STATUS_PEDIDOS = (
#vai ser feito assim(chave, valor)
    #   ("PENDENTE","PENDENTE"),
    #  ("CANCELADO","CANCELADO"),
    # ("FINALIZADO", "FINALIZADO")
    #)

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    status = Column("Status", String) #pendente, cancelado, finalizado 
    usuario = Column("usuario", ForeignKey("usuarios.id"))
    preco = Column("preco", Float)
    itens = relationship("ItemPedido", cascade="all, delete")

    def __init__(self, usuario, status="pendente", preco=0):
        """Inicializa uma nova instância de Pedido.

        Args:
            usuario (int): ID do usuário proprietário.
            status (str, optional): Estado inicial do pedido. Padrão: 'pendente'.
            preco (float, optional): Valor inicial do pedido. Padrão: 0.
        """

        self.usuario = usuario
        self.preco = preco
        self.status = status


    def calcular_preco(self):
        """Recalcula o preço total do pedido com base nos itens cadastrados.

        Percorre todos os itens presentes na relação 'self.itens' e atualiza
        o atributo 'self.preco' com a soma do valor unitário multiplicado pela quantidade.
        """
        #percorrer todos os itens dos pedidos
        #somar todos os precos de todos os itens dos pedidos
        #editar no campo "preco" o valor final do preco do pedido
        self.preco = sum(item.preco_unitario * item.quantidade for item in self.itens)
        


#itensPedidos
class ItemPedido(Base):
    """Representa a tabela 'itens_pedido' no banco de dados SQLite.

    Atributos:
        id (int): Chave primária autoincrementada do item.
        quantidade (int): Quantidade de unidades do produto.
        sabor (str): Descrição/sabor do produto.
        tamanho (str): Tamanho especificado do produto (ex: 'familia', 'media').
        preco_unitario (float): Preço individual de uma unidade.
        pedido (int): Chave estrangeira que vincula o item ao pedido correspondente.
    """

    __tablename__= "itens_pedido"

    id = Column("id", Integer, primary_key=True, autoincrement=True)
    quantidade = Column("quantidade", Integer)
    sabor = Column("sabor", String)
    tamanho = Column("tamanho", String)
    preco_unitario = Column("preco_unitario", Float)
    pedido = Column("pedido", ForeignKey("pedidos.id"))


    def __init__(self, quantidade, sabor, tamanho, preco_unitario, pedido ):
        """Inicializa uma nova instância de ItemPedido.

        Args:
            quantidade (int): Número de unidades.
            sabor (str): Descrição ou sabor do item.
            tamanho (str): Tamanho do produto.
            preco_unitario (float): Preço por unidade.
            pedido (int): ID do pedido ao qual o item pertence.
        """
        self.quantidade = quantidade
        self.sabor = sabor
        self.tamanho = tamanho
        self.preco_unitario = preco_unitario
        self.pedido = pedido

#executa a criação dos metadados do banco de dados (cria efetivamente as tabelas no banco de dados)
