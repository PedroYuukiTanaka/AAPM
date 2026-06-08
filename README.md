# Sistema AAPM - Estoque e Armários

Sistema administrativo para a AAPM da Escola SENAI Francisco Matarazzo, com controle de estoque, armários, notificações, relatórios, auditoria e acesso por roles.

## Stack

- Backend: FastAPI, SQLAlchemy, Alembic, JWT, SQLite em desenvolvimento.
- Frontend: React, Vite, Axios e CSS modular por página.
- Banco: SQLite local (`aapm.db`). A modelagem é compatível com migração futura para PostgreSQL.

## Modelagem principal

- `roles`: ADMIN, MANAGER e USER, com permissões por módulo.
- `users`: usuários autenticados, role, status e dados de contato.
- `products`: estoque, preços, tipo, estoque mínimo e nível visual.
- `sizes`: tamanhos dinâmicos para Roupas e APIs.
- `product_sizes`: quantidade por tamanho.
- `armarios`: mapa físico dos armários e dados do ocupante atual.
- `armario_rents`: histórico de locações.
- `notifications`: alertas de estoque e vencimento.
- `audit_logs`: trilha de auditoria de produtos, armários, usuários e tamanhos.
- `system_configs`: espaço para configurações globais futuras.

## Como executar

```bash
pip install -r requirements.txt
python -m alembic upgrade head
python seed.py
python create_admin.py
uvicorn app.main:app --reload
```

Em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

Credenciais iniciais:

- E-mail: `admin@aapm.com`
- Senha: `admin123`

## Validação

```bash
python -m compileall app
cd frontend
npm run build
```
# Esse sistema é um teste!
