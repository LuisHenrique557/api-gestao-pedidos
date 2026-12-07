# 🍕 API de Gestão de Pedidos e Pizzaria

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-D71F00?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlalchemy.org/)
[![JWT](https://img.shields.io/badge/JWT-Protected-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)](https://jwt.io/)

API RESTful completa para gerenciamento do ciclo de vida de pedidos em uma pizzaria/restaurante. O sistema conta com controle de acesso baseado em funções (RBAC), autenticação JWT assunta por hash seguro e persistência relacional com ORM e controle de migrações de banco de dados.

---

## 📌 Funcionalidades Principais

- **Autenticação e Segurança (RBAC)**:
  - Cadastro de usuários com hash de senha utilizando **Bcrypt**.
  - Login e geração de **Tokens JWT** (suporte a OAuth2 Password Bearer para Swagger UI).
  - Controle de privilégios diferenciando usuários comuns de **Administradores**.
  - Rota dedicada de **Refresh Token** para renovação de sessão sem reautenticação manual.

- **Gestão de Comandas e Pedidos**:
  - Criação de pedidos vazios vinculados ao cliente autenticado.
  - Adição e remoção dinâmica de itens (sabor, tamanho, quantidade, preço unitário).
  - **Recálculo automático** do valor total do pedido no banco a cada alteração no carrinho.
  - Controle do fluxo de estados do pedido (`pendente`, `FINALIZADO`, `CANCELADO`).
  - Restrição de visualização: clientes acessam apenas seus próprios pedidos, enquanto administradores visualizam todas as comandas do sistema.

---

## 🛠️ Tecnologias e Ferramentas

- **Linguagem**: Python 3.10+
- **Framework Web**: FastAPI & Uvicorn (ASGI)
- **Banco de Dados & ORM**: SQLite + SQLAlchemy 2.0
- **Migrações de Banco**: Alembic
- **Segurança & Criptografia**: Passlib (Bcrypt) + PyJWT / python-jose
- **Validação de Dados**: Pydantic v2 (ConfigDict & Schemas)
- **Variáveis de Ambiente**: python-dotenv

---

## 📂 Estrutura do Projeto

```text
API/
├── alembic/              # Scripts e histórico de migrações de banco de dados
├── alembic.ini           # Configurações do Alembic
├── autenticacao_rota.py  # Endpoints de cadastro, login, formulário OAuth2 e refresh token
├── dependencia.py        # Injeção de dependências (Sessão DB e Validação de JWT)
├── main.py               # Ponto de entrada da aplicação e configuração do FastAPI
├── modelo.py             # Mapeamento ORM do SQLAlchemy (Usuario, Pedido, ItemPedido)
├── ordens_rota.py        # Endpoints de gerenciamento de comandas e carrinho
├── schemas.py            # Schemas do Pydantic v2 para validação e serialização JSON
├── .env.exemple          # Exemplo de variáveis de ambiente requeridas
├── .gitignore            # Arquivos e diretórios ignorados pelo Git
└── requirements.txt      # Dependências e bibliotecas do projeto