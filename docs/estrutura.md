# Arquitetura do sistema

Sistema Modular, backend e frontend separados

## Backend

backend
├── alembic/
├── app
│ ├── services/
│ ├── routes/
│ ├── config.py # global configs
│ ├── models.py # global models
│ ├── exceptions.py # global exceptions
│ ├── pagination.py # global module e.g. pagination
│ ├── database.py # db connection related stuff
│ ├── schemas.py
│ ├── security.py
│ └── main.py
├── tests/
│ ├── orcamento/
│ ├── empresa/ # testes separados por funcionalidade
├── templates/
│ └── index.html
├── scripts/ # se preciso
├── .env
├── .gitignore
├── docker-compose.yml
├── logging.ini
└── alembic.ini

**Tecnologias**

- Fastapi
- Pydantic
- SQLModel
- Alembic
- Docker
- PostgreSQL
- uv
- Pytest

## Frontend

frontend
├── public/assets/images
├── src
│ ├── client/
│ ├── components/
│ ├── hooks/
│ ├── lib/
│ ├── routes/
│ ├── index.css
│ ├── main.tsx
│ ├── routeTree.gen.ts
│ ├── vite-env.d.ts
│ └── utils.ts
├── tests/
│ ├── utils/
│ ├── config.ts
│ └── arquivos de teste .spec.ts
├── .env
├── .gitignore
├── .dockerignore
├── Dockerfile.playwright
└── index.html

**Tecnologias**

- React + Vite
- TailwindCSS
- TypeScript

## Produção

Pretendo manter em uma VPS simples todos os dois serviços(back e front)

## CI/CD

- Github Actions + Gateway do SonarQube
