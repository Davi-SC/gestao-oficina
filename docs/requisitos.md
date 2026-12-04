# Histórias de Usuário

## Empresa

- US_E01: Empresa se cadastra e faz login
- US_E02: Empresa cria/edita modelos de orçamento (estrutura, textos padrão e flag permite_questionamento).
- US_E03: Empresa cria orçamento com itens, define se é questionável e gera um link público (com token único) para o cliente.
- US_E04: Empresa recebe notificações (aprovado/negado/questionado)
- US_E05: Empresa finaliza orçamento (sucesso, serviço iniciado)
- US_E06: Empresa pode editar orçamento, a partir das negociações com o cliente
- US_E07: Empresa visualiza histórico de negociações

## Cliente

- US_C01: Cliente recebe notificação (com o link para acessar o orçamento)
- US_C02: Cliente pode aprovar, recusar ou questionar(se permitido) os itens
- US_C03: Cliente recebe notificação de alteração do orçamento

# Funcionamento dos orçamentos

O orçamento será feito a partir de um formulário na página da empresa, onde irá selecionar o modelo de orçamento e os serviços/peças que deseja incluir, logo depois irá gerar um link para o cliente.

# Funcionamento das negociações

O cliente poderá selecionar a parte do orçamento que quer negociar/questionar. Por exemplo, poderá selecionar uma peça que a empresa colocou e dizer que não quer colocar a peça ou que ja tem a peça comprada e a empresa não precisa cobrar por ela.

Outro exemplo, é ele pode recusar um serviço ou serviço e peça juntos.
