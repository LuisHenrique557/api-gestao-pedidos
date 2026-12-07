"""Módulo de Rotas de Gestão de Pedidos e Itens do Carrinho.

Este arquivo concentra as regras de negócio para criação de comanda, adição 
e remoção de itens com recálculo automático de preço, alteração de status 
(cancelar/finalizar), consultas individuais e listagens de pedidos.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencia import Pegar_sessao, verificar_token
from schemas import PedidoSchema, ItemPedidoSchemas, ResponsePedidoSchema
from modelo import Pedido, Usuario, ItemPedido
from typing import List

#vamos passar por parametro primeiro o nome da rota, depois o prefixo e por ultimo as tags
ordens_router = APIRouter(prefix="/pedidos", tags=["pedidos"], dependencies=[Depends(verificar_token)])


@ordens_router.get("/")
async def home():
    """
    Endpoint(rota) para listar todos os pedidos;
    Todas as rotas dos pedidos precisam de autenticação
    """
    return {"message": "Listando todos os pedidos"}


@ordens_router.post("/pedido")
async def criar_pedido(pedido_schema: PedidoSchema, secao: Session = Depends(Pegar_sessao)):
    """Cria um novo pedido vazio vinculado ao ID do usuário informado no payload.

    Recebe o ID do usuário proprietário e registra uma nova comanda sem itens no banco de dados.

    Args:
        pedido_schema (PedidoSchema): Dados de entrada contendo o ID do usuário.
        secao (Session): Sessão ativa com o banco SQLite (injetada via Pegar_sessao).

    Returns:
        dict: Dicionário contendo a mensagem de confirmação e o ID do pedido criado.
    """


    novo_pedido = Pedido(usuario=pedido_schema.id_usuario)
    secao.add(novo_pedido)
    secao.commit()
    return {"mensagem": f"Pedido criado com sucesso. ID do Pedido: {novo_pedido.id}"}


@ordens_router.post("/pedido/cancelar/{id_pedido}")
async def cancelar_pedido(id_pedido: int, secao: Session = Depends(Pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    """Altera o campo 'status' do pedido especificado para 'CANCELADO'.

    Verifica a existência do pedido e valida se o usuário solicitante é o proprietário
    da comanda ou um administrador antes de efetivar o cancelamento.

    Args:
        id_pedido (int): Identificador único do pedido passado na URL.
        secao (Session): Sessão ativa com o banco SQLite (injetada via Pegar_sessao).
        usuario (Usuario): Dados do usuário autenticado (injetado via verificar_token).

    Raises:
        HTTPException (404): Se o pedido informado não for encontrado no banco de dados.
        HTTPException (403): Se o usuário logado não for o proprietário do pedido nem admin.

    Returns:
        dict: Dicionário contendo mensagem de sucesso e os dados do pedido cancelado.
    """

    pedido = secao.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")

    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="VocÊ nõ tem autoização para cancelar esse pedido")

    # usuario.admin = True
    # usuario.id = pedido.usuario
    pedido.status = "CANCELADO"
    secao.commit()
    return {
        "mensagem": f"Pedido número: {id_pedido} cancelado com sucesso",
        "pedido": pedido.id,
        "status": pedido.status,
        "usuario": pedido.usuario,
        "preco": pedido.preco
    }


@ordens_router.get("/listar")
async def listar_todos_pedidos(secao: Session = Depends(Pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    """Retorna a lista completa de todos os pedidos cadastrados no banco de dados.

    Operação com controle de acesso exclusivo para usuários que possuem privilégios de administrador.

    Args:
        secao (Session): Sessão ativa com o banco SQLite (injetada via Pegar_sessao).
        usuario (Usuario): Dados do usuário autenticado (injetado via verificar_token).

    Raises:
        HTTPException (403): Se o usuário logado não possuir perfil de administrador.

    Returns:
        List[ResponsePedidoSchema]: Lista contendo todos os pedidos registrados na base.
    """

    if not usuario.admin:
        raise HTTPException(status_code=401, detail="VocÊ nõ tem autoização para fazer essa operação")

    else:
        pedidos = secao.query(Pedido).all()
        return {
            "pedidos": pedidos
        }



@ordens_router.post("/pedido/adicionar-item/{id_pedido}")
async def adicionar_item_pedido(id_pedido:int,
                                item_pedido_schema:ItemPedidoSchemas,
                                secao: Session = Depends(Pegar_sessao), 
                                usuario: Usuario = Depends(verificar_token)):
    """Adiciona um novo item ao pedido especificado e recalcula o valor total.

    Instancia um novo ItemPedido vinculado ao ID da comanda, recarrega a lista de itens
    no objeto Pedido e executa o método calcular_preco() para atualizar o valor total.

    Args:
        id_pedido (int): Identificador único do pedido passado na URL.
        item_pedido_schema (ItemPedidoSchemas): Dados do produto (quantidade, sabor, tamanho, preço unitário).
        secao (Session): Sessão ativa com o banco SQLite (injetada via Pegar_sessao).
        usuario (Usuario): Dados do usuário autenticado (injetado via verificar_token).

    Raises:
        HTTPException (404): Se o pedido informado não for encontrado no banco de dados.
        HTTPException (403): Se o usuário não for o dono do pedido nem administrador.

    Returns:
        dict: Dicionário com mensagem de confirmação e o preço total recalculado do pedido.
    """
    
    pedido = secao.query(Pedido).filter(Pedido.id==id_pedido).first()

    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não existente")

    elif not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="Vocẽ não tem autorização para fazer essa ação")

    item_pedido = ItemPedido(item_pedido_schema.quantidade,
                             item_pedido_schema.sabor,
                             item_pedido_schema.tamanho,
                             item_pedido_schema.preco_unitario,
                             id_pedido)
    secao.add(item_pedido)
    secao.commit()
    secao.refresh(pedido)
    pedido.calcular_preco()
    secao.commit()
    return{
        "mensagem": "Item criado com sucesso",
        "preco_pedido": pedido.preco,
    }

@ordens_router.post("/pedido/remover-item/{id_item_pedido}")
async def remover_item_pedido(
    id_item_pedido: int,
    secao: Session = Depends(Pegar_sessao),
    usuario: Usuario = Depends(verificar_token),
):
    """Deleta um item do banco de dados e subtrai o valor do pedido correspondente.

    Localiza o item pelo ID, identifica o pedido associado, valida as permissões de acesso,
    remove o registro e executa calcular_preco() para recalcular o valor do pedido.

    Args:
        id_item_pedido (int): Identificador único do item a ser removido passado na URL.
        secao (Session): Sessão ativa com o banco SQLite (injetada via Pegar_sessao).
        usuario (Usuario): Dados do usuário autenticado (injetado via verificar_token).

    Raises:
        HTTPException (404): Se o item especificado não for encontrado na base de dados.
        HTTPException (403): Se o usuário não for o dono do pedido nem administrador.

    Returns:
        dict: Dicionário contendo mensagem de sucesso, quantidade restante de itens e dados do pedido.
    """

    
    item_pedido = (
        secao.query(ItemPedido).filter(ItemPedido.id == id_item_pedido).first()
    )
    pedido = secao.query(Pedido).filter(Pedido.id == item_pedido.pedido).first()

    if not item_pedido:
        raise HTTPException(
            status_code=400, detail="Item no pedido não existente"
        )

    elif not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(
            status_code=401,
            detail="Você não tem autorização para fazer essa ação",
        )

    secao.delete(item_pedido)
    pedido.calcular_preco()
    secao.commit()

    return {
        "mensagem": "Item removido com sucesso",
        "quantiddade_item_pedido": len(pedido.itens),
        "pedido": pedido,
    }

# finalizar um pedido
@ordens_router.post("/pedido/finalizar/{id_pedido}")
async def finalizar_pedido(id_pedido: int, secao: Session = Depends(Pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    """Altera o campo 'status' do pedido especificado para 'FINALIZADO'.

    Valida a existência da comanda e confirma se o usuário autenticado é o dono do pedido
    ou um administrador antes de atualizar o status da compra.

    Args:
        id_pedido (int): Identificador único do pedido passado na URL.
        secao (Session): Sessão ativa com o banco SQLite (injetada via Pegar_sessao).
        usuario (Usuario): Dados do usuário autenticado (injetado via verificar_token).

    Raises:
        HTTPException (404): Se o pedido informado não for encontrado no banco de dados.
        HTTPException (403): Se o usuário logado não for o proprietário do pedido nem admin.

    Returns:
        dict: Dicionário com mensagem de confirmação e o objeto do pedido finalizado.
    """


    pedido = secao.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")

    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="VocÊ nõ tem autoização para cancelar esse pedido")

    # usuario.admin = True
    # usuario.id = pedido.usuario
    pedido.status = "FINALIZADO"
    secao.commit()
    return {
        "mensagem": f"Pedido número: {pedido.id} Finalizado com sucesso",
        "pedido": pedido,
    }

# visualizar 1 pedido
@ordens_router.get("/pedido/{id_pedido}")
async def visualizar_pedido(id_pedido: int, secao: Session = Depends(Pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    """Retorna a contagem de itens e os detalhes de um pedido específico.

    Exige autenticação via JWT. O acesso é liberado apenas se o usuário
    for o proprietário do pedido ou se for um administrador do sistema.

    Args:
        id_pedido (int): Identificador único do pedido passado na URL.
        secao (Session): Sessão ativa com o banco SQLite (injetada via
          Pegar_sessao).
        usuario (Usuario): Dados do usuário autenticado (injetado via
          verificar_token).

    Returns:
        dict: Dicionário contendo a quantidade de itens e o objeto do pedido.
    """


    pedido = secao.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido:
        raise HTTPException(status_code=400, detail="Pedido não encontrado")
    
    if not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code=401, detail="VocÊ nõ tem autoização para cancelar esse pedido")

    return{
        "quantidade_itens_pedido": len(pedido.itens),
        "pedido": pedido
    }
#visualizar todos os pedidos
@ordens_router.get("/listar/pedidos-usuario", response_model=List[ResponsePedidoSchema])
async def listar_pedidos(secao: Session = Depends(Pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    """Retorna a lista de pedidos pertencentes apenas ao usuário que está logado.

    Filtra a tabela de pedidos no SQLite utilizando o ID do usuário obtido através do Token JWT.

    Args:
        secao (Session): Sessão ativa com o banco SQLite (injetada via Pegar_sessao).
        usuario (Usuario): Dados do usuário autenticado (injetado via verificar_token).

    Returns:
        List[ResponsePedidoSchema]: Lista com os pedidos associados ao usuário logado.
    """


    pedidos = secao.query(Pedido).filter(Pedido.usuario==usuario.id).all()
    return pedidos