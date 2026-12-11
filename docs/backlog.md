# Backlog do MVP — Gestão de Oficina (Orçamentos e Negociações)

Este backlog consolida os requisitos de negócio, modelo de dados, máquina de estados e arquitetura definidos em:

- [requisitos.md](./requisitos.md)
- [estrutura.md](./estrutura.md)
- [er_diagram.puml](./er_diagram.puml)
- [casos_uso.puml](./casos_uso.puml)
- [state_machine.puml](./state_machine.puml)

---

## Legenda de Prioridade

- **P0 (Crítico)**: Base obrigatória para o MVP funcionar de ponta a ponta.
- **P1 (Alto)**: Essencial para completar a proposta de valor do MVP (renegociação, histórico, notificações).
- **P2 (Médio)**: Qualidade, automação de entrega e acabamento para produção.

---

## Épico 1: Fundação, Infraestrutura e Setup do Projeto

- [ ] **BK-01 [P0] — Estrutura inicial do Backend**
  - Configurar projeto Python com `uv`, FastAPI, Pydantic, SQLModel, Alembic e Pytest seguindo a estrutura de [estrutura.md](./estrutura.md).
  - Configurar `config.py`, `database.py`, `exceptions.py`, `pagination.py`, `logging.ini` e `.env`.
  - **Critério de aceite**: API sobe localmente com endpoint de healthcheck (`/health`) respondendo `200 OK`.

- [ ] **BK-02 [P0] — Banco de dados PostgreSQL e Docker**
  - Criar `docker-compose.yml` com PostgreSQL e serviço do backend.
  - Configurar Alembic e gerar migration inicial com todas as tabelas do [er_diagram.puml](./er_diagram.puml): `Empresa`, `Cliente`, `Modelo_Orcamento`, `Orcamento`, `Item_Orcamento`, `Renegociacao`, `Historico_Orcamento`.
  - **Critério de aceite**: `alembic upgrade head` cria todo o schema sem erros no PostgreSQL containerizado.

- [ ] **BK-03 [P0] — Estrutura inicial do Frontend**
  - Configurar projeto React + Vite + TypeScript + TailwindCSS + roteamento (`src/routes`, `routeTree.gen.ts`) e cliente HTTP (`src/client/`).
  - **Critério de aceite**: Aplicação sobe localmente e consome o `/health` do backend com CORS configurado.

---

## Épico 2: Autenticação da Empresa e Gestão de Clientes (`US_E01`)

- [ ] **BK-04 [P0] — Cadastro e Login de Empresa (Backend)**
  - **Ref**: `US_E01` | **Entidade**: `Empresa`
  - Implementar hash de senha e autenticação JWT em `security.py`.
  - Endpoints: `POST /auth/register`, `POST /auth/login`, `GET /auth/me`.
  - Validar unicidade de `email` e `cnpj`.
  - **Critério de aceite**: Empresa consegue se cadastrar, autenticar e acessar rotas protegidas com Bearer Token; rotas privadas retornam `401` sem token válido.

- [ ] **BK-05 [P0] — Telas de Cadastro e Login (Frontend)**
  - **Ref**: `US_E01`
  - Criar páginas de login e cadastro da empresa, persistência de sessão e proteção de rotas privadas.
  - **Critério de aceite**: Usuário consegue criar conta, logar, ser redirecionado ao painel e fazer logout.

- [ ] **BK-06 [P0] — CRUD de Clientes da Empresa (Backend + Frontend)**
  - **Ref**: Pré-requisito de `US_E03` | **Entidade**: `Cliente`
  - Endpoints autenticados para criar, listar (com paginação/busca), editar e visualizar clientes vinculados à `id_empresa` logada.
  - Tela de listagem e modal/formulário de cadastro rápido de cliente (também acessível ao criar orçamento).
  - **Critério de aceite**: Uma empresa só visualiza e gerencia seus próprios clientes (isolamento multi-tenant por `id_empresa`).

---

## Épico 3: Modelos de Orçamento (`US_E02`)

- [ ] **BK-07 [P0] — CRUD de Modelos de Orçamento (Backend)**
  - **Ref**: `US_E02` | **Entidade**: `Modelo_Orcamento`
  - Endpoints para criar, listar, editar e remover/arquivar modelos (`nome`, `estrutura`, `texto_padrao`, `permite_renegociacao`).
  - **Critério de aceite**: Empresa consegue cadastrar e atualizar modelos respeitando isolamento por `id_empresa`.

- [ ] **BK-08 [P0] — Interface de Modelos de Orçamento (Frontend)**
  - **Ref**: `US_E02`
  - Tela para listar, criar e editar modelos de orçamento com configuração de texto padrão e toggle de `permite_renegociacao`.
  - **Critério de aceite**: Alterações salvas ficam imediatamente disponíveis para seleção no formulário de criação de orçamento.

---

## Épico 4: Criação de Orçamentos e Link Público (`US_E03`, `US_E05`)

- [ ] **BK-09 [P0] — Criação e Listagem de Orçamentos com Itens (Backend)**
  - **Ref**: `US_E03` | **Entidades**: `Orcamento`, `Item_Orcamento`, `Historico_Orcamento`
  - Endpoint `POST /orcamentos`: recebe `id_cliente`, `id_modelo_orcamento`, `ativo_descricao`, `permite_renegociacao` e lista de itens (`descricao`, `observacao`, `quantidade`, `valor_unitario_cents`).
  - Calcular `valor_total_cents` no servidor a partir dos itens.
  - Gerar `token_acesso` único e criptograficamente seguro (ex.: UUIDv4 / `secrets.token_urlsafe`).
  - Definir status inicial como `Orcamento_Em_Aberto` e registrar evento inicial em `Historico_Orcamento` com `snapshot_orcamento`.
  - Endpoints `GET /orcamentos` (com filtro por status e paginação) e `GET /orcamentos/{id}`.
  - **Critério de aceite**: Orçamento é criado com total calculado corretamente, token único gerado e primeiro snapshot salvo no histórico.

- [ ] **BK-10 [P0] — Formulário de Orçamento e Painel da Empresa (Frontend)**
  - **Ref**: `US_E03`
  - Dashboard/listagem de orçamentos com badge de status, filtros e botão de copiar link público (`/orcamento/{token}`).
  - Formulário dinâmico: selecionar cliente, selecionar modelo (pré-preenchendo textos/flag de renegociação), informar `ativo_descricao`, adicionar/remover itens com cálculo automático de subtotal e total.
  - **Critério de aceite**: Empresa cria um orçamento completo e recebe imediatamente o link público pronto para envio ao cliente.

- [ ] **BK-11 [P0] — Finalização de Orçamento (Backend + Frontend)**
  - **Ref**: `US_E05` | **Transição**: `Orcamento_Aprovado -> Orcamento_Finalizado`
  - Endpoint `POST /orcamentos/{id}/finalizar` validando que o status atual é `Orcamento_Aprovado`.
  - Registrar transição em `Historico_Orcamento`.
  - Botão "Finalizar Orçamento" no painel da empresa (visível apenas quando aprovado).
  - **Critério de aceite**: Tentativas de finalizar orçamento em outro status retornam `409 Conflict` / `400 Bad Request`.

---

## Épico 5: Portal Público do Cliente e Máquina de Estados (`US_C02`)

- [ ] **BK-12 [P0] — Visualização Pública do Orçamento via Token (Backend + Frontend)**
  - **Ref**: `US_C02` (UC7)
  - Endpoint público `GET /public/orcamentos/{token}` retornando dados da empresa, cliente, modelo (`texto_padrao`), `ativo_descricao`, itens, `valor_total_cents`, `status_orcamento` e `permite_renegociacao` (sem expor dados sensíveis).
  - Página pública responsiva exibindo o orçamento formatado e ações disponíveis conforme o status atual.
  - **Critério de aceite**: Token inválido retorna `404`; cliente visualiza todos os itens e valores sem precisar de login.

- [ ] **BK-13 [P0] — Aprovação e Recusa pelo Cliente (Backend + Frontend)**
  - **Ref**: `US_C02` (UC8, UC9) | **Transições**:
    - `Orcamento_Em_Aberto -> Orcamento_Aprovado`
    - `Orcamento_Em_Aberto -> Orcamento_Cancelado`
    - `Orcamento_Em_Renegociacao -> Orcamento_Cancelado`
  - Endpoints `POST /public/orcamentos/{token}/aprovar` e `POST /public/orcamentos/{token}/recusar`.
  - Centralizar validação de transições da máquina de estados em um serviço dedicado (`services/orcamento_state.py`).
  - Registrar eventos em `Historico_Orcamento`.
  - Botões de Aprovar e Recusar com modal de confirmação na página pública.
  - **Critério de aceite**: Transições inválidas são bloqueadas pela máquina de estados; após aprovar ou cancelar, as ações são desabilitadas na UI.

---

## Épico 6: Renegociação, Edição e Histórico (`US_C02`, `US_E06`, `US_E07`)

- [ ] **BK-14 [P1] — Solicitação de Questionamento/Renegociação pelo Cliente (Backend + Frontend)**
  - **Ref**: `US_C02` (UC10) | **Entidade**: `Renegociacao` | **Transição**: `Orcamento_Em_Aberto -> Orcamento_Em_Renegociacao`
  - Endpoint `POST /public/orcamentos/{token}/renegociar` (permitido apenas se `permite_renegociacao == true` e status permitir).
  - Salvar registro em `Renegociacao` (`descricao`, `observacao`, `data`) e evento em `Historico_Orcamento`.
  - Formulário na página pública para o cliente enviar contraproposta/questionamento sobre o orçamento.
  - **Critério de aceite**: Se `permite_renegociacao` for `false`, o botão não aparece na UI e o backend rejeita a requisição com `403`/`400`.

- [ ] **BK-15 [P1] — Edição de Orçamento e Resposta à Renegociação pela Empresa (Backend + Frontend)**
  - **Ref**: `US_E06` (UC5) | **Transições**:
    - `Orcamento_Em_Renegociacao -> Orcamento_Em_Renegociacao` (Empresa contrapropôs / editou)
    - `Orcamento_Em_Renegociacao -> Orcamento_Aprovado` (Empresa aceitou renegociação)
  - Endpoints para editar itens/valores do orçamento em renegociação (recalculando `valor_total_cents`), enviar contraproposta ou aceitar a renegociação.
  - Salvar novo snapshot completo em `Historico_Orcamento` a cada alteração.
  - Interface na tela de detalhes do orçamento para a empresa ver o questionamento do cliente, editar itens/valores e reenviar ou aceitar.
  - **Critério de aceite**: Cliente passa a ver os valores atualizados ao abrir o mesmo link público.

- [ ] **BK-16 [P1] — Linha do Tempo / Histórico de Negociações (Backend + Frontend)**
  - **Ref**: `US_E07` (UC6) | **Entidades**: `Historico_Orcamento`, `Renegociacao`
  - Endpoint `GET /orcamentos/{id}/historico` retornando eventos ordenados cronologicamente com `tipo_evento`, `data`, `descricao` e `snapshot_orcamento`.
  - Componente de timeline na página de detalhes do orçamento permitindo inspecionar versões anteriores (snapshots) e mensagens de renegociação.
  - **Critério de aceite**: Todas as ações (criação, questionamento, edição/contraproposta, aprovação, recusa, finalização) aparecem na timeline em ordem cronológica.

---

## Épico 7: Notificações (`US_E04`, `US_C01`, `US_C03`)

- [ ] **BK-17 [P1] — Serviço de Notificações por E-mail (Backend)**
  - **Ref**: `US_E04`, `US_C01`, `US_C03`
  - Criar módulo de envio de e-mail (SMTP / provedor transacional configurável via `.env`) com templates HTML simples em `backend/templates/`.
  - Disparar notificações de forma assíncrona (`BackgroundTasks` do FastAPI) nos eventos:
    1. Orçamento criado -> e-mail para o **Cliente** com o link público (`US_C01`).
    2. Cliente aprovou / recusou / questionou -> e-mail para a **Empresa** (`US_E04`).
    3. Empresa editou / contrapropôs / aceitou renegociação -> e-mail para o **Cliente** (`US_C03`).
  - **Critério de aceite**: Falhas no envio de e-mail são logadas sem quebrar a transação principal do orçamento.

- [ ] **BK-18 [P2] — Central de Notificações In-App para a Empresa (Opcional no MVP)**
  - **Ref**: `US_E04`
  - Indicador visual no painel da empresa destacando orçamentos com atualizações recentes do cliente (aprovado, recusado, questionado).
  - **Critério de aceite**: Empresa visualiza rapidamente pendências sem depender apenas do e-mail.

---

## Épico 8: Testes, Qualidade e Deploy (CI/CD + VPS)

- [ ] **BK-19 [P1] — Testes Automatizados no Backend (Pytest)**
  - Cobrir fluxos críticos em `backend/tests/empresa/` e `backend/tests/orcamento/`:
    - Autenticação e isolamento multi-tenant.
    - Cálculo de `valor_total_cents`.
    - Todas as transições válidas e inválidas da máquina de estados (`state_machine.puml`).
    - Registro de snapshots no `Historico_Orcamento`.
  - **Critério de aceite**: Suíte Pytest passa com banco de testes isolado.

- [ ] **BK-20 [P2] — Testes E2E no Frontend (Playwright)**
  - Configurar `Dockerfile.playwright` e `frontend/tests/` cobrindo o fluxo principal ponta a ponta:
    - Empresa faz login -> cria modelo -> cria orçamento -> cliente acessa link público -> cliente questiona -> empresa edita -> cliente aprova -> empresa finaliza.
  - **Critério de aceite**: Teste E2E roda em headless no CI sem flakiness.

- [ ] **BK-21 [P2] — Pipeline CI/CD e Deploy em VPS**
  - Configurar GitHub Actions rodando lint, Pytest, build do frontend e análise no SonarQube Gateway.
  - Configurar `docker-compose.prod.yml` com proxy reverso (Nginx/Caddy + HTTPS) para servir backend e frontend na VPS.
  - **Critério de aceite**: Push na branch `main` valida qualidade no CI e permite deploy reproduzível na VPS.

---

## Sugestão de Ordem de Execução (Sprints do MVP)

| Sprint       | Foco                                           | Itens                                                |
| :----------- | :--------------------------------------------- | :--------------------------------------------------- |
| **Sprint 1** | Fundação + Auth + Cadastros Base               | BK-01, BK-02, BK-03, BK-04, BK-05, BK-06             |
| **Sprint 2** | Modelos + Criação de Orçamentos + Link Público | BK-07, BK-08, BK-09, BK-10, BK-12                    |
| **Sprint 3** | Máquina de Estados + Renegociação + Histórico  | BK-11, BK-13, BK-14, BK-15, BK-16                    |
| **Sprint 4** | Notificações + Testes + CI/CD + Deploy VPS     | BK-17, BK-19, BK-20, BK-21 (+ BK-18 se houver folga) |

---

## Fora do Escopo do MVP (Backlog Futuro)

- Integração de notificações via WhatsApp / SMS.
- Geração de PDF estilizado para download/impressão do orçamento.
- Controle financeiro, faturamento, emissão de NF-e ou pagamentos online.
- Controle de estoque de peças e gestão de ordens de serviço (OS) pós-aprovação.
- Múltiplos usuários/perfis de permissão dentro da mesma empresa (RBAC).
