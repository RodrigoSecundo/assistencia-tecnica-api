# API de Gestão de Ordens de Serviço

Projeto desenvolvido em FastAPI para controlar o fluxo operacional de uma assistência técnica: autenticação, clientes, ordens de serviço, peças, histórico de movimentações e relatórios.

A proposta foi organizada para ir além de um CRUD simples. As regras principais da avaliação estão implementadas na camada de services: bloqueio de conclusão sem técnico, bloqueio de edição de OS concluída, limite de 5 ordens ativas por técnico, histórico de status, controle de estoque sem saldo negativo e cancelamento com motivo obrigatório.

## Stack

- Python 3.14
- FastAPI
- SQLAlchemy 2
- Alembic
- SQLite
- JWT com PyJWT
- Testes com pytest
- Integração externa com ViaCEP

## Estrutura

```text
app/
  api/
    deps.py
    router.py
    routes/
  core/
  db/
  middlewares/
  models/
  repositories/
  schemas/
  services/
  seed.py
alembic/
tests/
postman/
```

## Regras de negócio cobertas

- Login, logout e rotas protegidas por JWT.
- Perfis: administrador, técnico e atendente.
- Busca de clientes por nome, CPF, e-mail ou telefone.
- Abertura, atribuição, atualização de status, histórico e encerramento de OS.
- Uma OS não pode ser concluída sem técnico responsável.
- Ordens concluídas e canceladas não podem ser editadas.
- Toda alteração de status gera histórico.
- Cada técnico pode ter no máximo 5 ordens ativas ao mesmo tempo.
- Controle de prioridade: baixa, média, alta e urgente.
- Cálculo automático de tempo de atendimento ao concluir a ordem.
- Cancelamento exige motivo.
- Controle de peças com bloqueio de estoque negativo e histórico de movimentações.
- Consumo de ViaCEP para preenchimento automático do endereço do cliente.
- Endpoints de relatório para status, atrasos, produtividade, peças e tempo médio.

## Como rodar

### 1. Criar e ativar o ambiente virtual

PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Instalar dependências

```powershell
python -m pip install -r requirements.txt
```

### 3. Configurar variáveis de ambiente

Se quiser personalizar a chave JWT ou o caminho do banco, copie o arquivo `.env.example` para `.env` e ajuste os valores.

### 4. Aplicar migrations

```powershell
alembic upgrade head
```

### 5. Popular o banco com dados iniciais

```powershell
python -m app.seed
```

Usuários criados na carga inicial:

- Admin: `admin@assistencia.com` / `admin123`
- Atendente: `atendente@assistencia.com` / `atendente123`
- Técnico: `tecnico@assistencia.com` / `tecnico123`

### 6. Subir a API

```powershell
uvicorn app.main:app --reload
```

A aplicação ficará disponível em `http://127.0.0.1:8000`.

### 7. Verificar se a API está no ar

Endpoint auxiliar de saúde:

```text
GET /health
```

## Documentação da API

### Swagger

Com a API rodando, acesse:

- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/redoc`

### Postman

A coleção pronta está em `postman/AssistenciaTecnicaAPI.postman_collection.json`.

Para importar e usar a documentação do Postman:

1. Abra o Postman.
2. Clique em `Import`.
3. Selecione o arquivo JSON da pasta `postman`.
4. Ajuste a variável `baseUrl` se necessário.
5. Execute `Autenticação > Login` e copie o token retornado.
6. Cole o token na variável `token` da coleção.
7. No menu da coleção, use `View Documentation` para abrir a documentação formatada.

## Principais endpoints

### Autenticação

- `POST /api/v1/auth/login`
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/me`

### Usuários

- `POST /api/v1/users`
- `GET /api/v1/users`
- `GET /api/v1/users/{user_id}`

### Clientes

- `POST /api/v1/clients`
- `GET /api/v1/clients?search=`
- `GET /api/v1/clients/{client_id}`
- `PATCH /api/v1/clients/{client_id}`

### Ordens de serviço

- `POST /api/v1/service-orders`
- `GET /api/v1/service-orders`
- `GET /api/v1/service-orders/{order_id}`
- `PATCH /api/v1/service-orders/{order_id}`
- `PATCH /api/v1/service-orders/{order_id}/assign-technician`
- `PATCH /api/v1/service-orders/{order_id}/status`
- `POST /api/v1/service-orders/{order_id}/parts`
- `POST /api/v1/service-orders/{order_id}/close`
- `POST /api/v1/service-orders/{order_id}/cancel`
- `GET /api/v1/service-orders/{order_id}/history`

### Peças

- `POST /api/v1/parts`
- `GET /api/v1/parts`
- `GET /api/v1/parts/{part_id}`
- `PATCH /api/v1/parts/{part_id}`
- `POST /api/v1/parts/{part_id}/stock`
- `GET /api/v1/parts/{part_id}/movements`

### Relatórios

- `GET /api/v1/reports/orders-by-status`
- `GET /api/v1/reports/overdue-orders`
- `GET /api/v1/reports/top-technicians`
- `GET /api/v1/reports/most-used-parts`
- `GET /api/v1/reports/average-service-time`

## Valores aceitos nos principais campos

- `role`: `administrador`, `tecnico`, `atendente`
- `priority`: `baixa`, `media`, `alta`, `urgente`
- `status`: `aberta`, `em_andamento`, `aguardando_peca`, `concluida`, `cancelada`
- `movement_type`: `entrada`, `saida`, `ajuste`

## Testes

Para rodar a suíte automatizada:

```powershell
pytest -q
```

Os testes atuais cobrem:

- revogação de token no logout;
- bloqueio de conclusão de OS sem técnico;
- bloqueio do sexto atendimento ativo para o mesmo técnico.

## Observações finais

- O banco principal fica no arquivo `assistencia_tecnica.db`.
- O projeto usa migrations com Alembic, então a criação do banco deve ser feita via `alembic upgrade head`.
- O preenchimento automático de endereço depende da disponibilidade do ViaCEP.
