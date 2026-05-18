# QTS - AT2 - Qualidade e Testes de Software

Projeto desenvolvido para a disciplina de **Qualidade e Testes de Software**, reunindo os conteúdos das aulas de API com Flask, testes automatizados, testes funcionais, testes E2E com Selenium, TDD e CI/CD.

A aplicação é uma API REST em Flask com uma interface web simples para cadastro e gerenciamento de usuários. O foco principal do projeto não é apenas "fazer funcionar", mas demonstrar qualidade: camadas separadas, testes em diferentes níveis, validações de comportamento e pipeline automatizada.

---

## Visão Geral

Funcionalidades principais:

- Cadastro de usuários com `name` e `role`.
- Definição automática de `role=user` quando nenhum papel é informado.
- Criação com `role` customizada, como `moderator`.
- Promoção de usuário para `admin`.
- Controle de status da conta com `active` e `inactive`.
- Desativação e reativação de usuários.
- Pontuação de reputação do usuário.
- Nível automático por pontos: `Bronze`, `Prata` e `Ouro`.
- Bloqueio de nomes duplicados.
- Listagem, busca, atualização e remoção de usuários.
- Interface web em HTML/JavaScript com cards, badges e ações rápidas.

Nova funcionalidade implementada com TDD:

> **Gestão de usuários com roles, status de conta e reputação por pontos**

Essa funcionalidade adiciona o campo `role`, permite promover usuários para `admin`, controla se a conta está `active` ou `inactive` e cria uma pontuação de reputação. A cada reconhecimento, o usuário recebe pontos e pode evoluir de `Bronze` para `Prata` e `Ouro`.

---

## Estrutura do Projeto

```text
AT2/
├── .github/
│   └── workflows/
│       └── ci.yml                  # Pipeline do GitHub Actions
├── app/
│   ├── routes/
│   │   └── user_routes.py          # Rotas HTTP da API
│   ├── services/
│   │   └── user_services.py        # Regras de negócio dos usuários
│   ├── templates/
│   │   └── users.html              # Interface web
│   └── __init__.py                 # Factory da aplicação Flask
├── tests/
│   ├── e2e/                        # Testes Selenium
│   ├── functional/                 # Testes de fluxo completo
│   ├── integration/                # Testes de API integrada ao service
│   └── unit/                       # Testes unitários
├── run.py                          # Entrada para execução local
├── requirements.txt                # Dependências do projeto
├── pyproject.toml                  # Configuração do Black e Pytest
├── .flake8                         # Configuração do Flake8
└── README.md
```

---

## Endpoints da API

| Método | Rota | Descrição |
| --- | --- | --- |
| `GET` | `/users` | Lista todos os usuários |
| `GET` | `/users/<id>` | Busca um usuário pelo ID |
| `POST` | `/users` | Cria um novo usuário |
| `PUT` | `/users/<id>` | Atualiza nome ou role |
| `POST` | `/users/<id>/promote` | Promove o usuário para `admin` |
| `POST` | `/users/<id>/deactivate` | Desativa a conta do usuário |
| `POST` | `/users/<id>/reactivate` | Reativa a conta do usuário |
| `POST` | `/users/<id>/points` | Adiciona pontos de reputação |
| `DELETE` | `/users/<id>` | Remove um usuário |

Exemplo de criação:

```json
{
  "name": "Maria",
  "role": "moderator"
}
```

Exemplo de resposta:

```json
{
  "id": 1,
  "name": "Maria",
  "role": "moderator",
  "status": "active",
  "points": 0,
  "level": "Bronze"
}
```

---

## TDD: RED, GREEN, REFACTOR

A funcionalidade de **roles, promoção, status e reputação de usuários** foi desenvolvida seguindo o ciclo de TDD.

### RED

Antes da implementação, foram definidos testes para os comportamentos esperados:

- Criar usuário com `role` padrão.
- Criar usuário com `role` customizada.
- Impedir cadastro com nome duplicado.
- Promover usuário existente para `admin`.
- Retornar erro ao promover usuário inexistente.
- Desativar e reativar usuário existente.
- Retornar erro ao desativar usuário inexistente.
- Adicionar pontos de reputação.
- Recalcular nível automaticamente conforme a pontuação.
- Rejeitar pontuação negativa.
- Exibir as roles corretamente na interface.
- Exibir o status da conta corretamente na interface.
- Exibir pontos e nível corretamente na interface.

Nessa fase, os testes falhavam porque a aplicação ainda não possuía os campos `role`, `status`, `points` e `level`, nem as rotas de promoção, alteração de status e pontuação.

### GREEN

Em seguida, foi implementado o código mínimo para os testes passarem:

- `user_services.py` passou a criar usuários com `role`.
- A regra de duplicidade por nome foi mantida no service.
- A função `promote_user` passou a atualizar a role para `admin`.
- As funções `deactivate_user` e `reactivate_user` passaram a controlar o status da conta.
- A função `award_user_points` passou a conceder pontos e recalcular o nível.
- `user_routes.py` recebeu a rota `POST /users/<id>/promote`.
- `user_routes.py` também recebeu as rotas `deactivate` e `reactivate`.
- `user_routes.py` recebeu a rota `POST /users/<id>/points`.
- `users.html` recebeu cards, badges, totalizador, botão de promoção, botão para ativar/desativar conta e botão de reconhecimento por pontos.

Após essa etapa, a suíte voltou a passar com `pytest`.

### REFACTOR

Com os testes passando, a estrutura foi organizada para manter responsabilidades claras:

- Regras de negócio concentradas em `app/services/user_services.py`.
- Rotas responsáveis apenas por entrada HTTP, resposta JSON e status code.
- Testes separados por nível: unitário, integração, funcional e E2E.
- README atualizado para documentar a funcionalidade atual.

---

## Testes Automatizados

A suíte possui **53 testes automatizados** distribuídos em quatro níveis.

| Tipo | Pasta | Quantidade atual | Requisito da atividade |
| --- | --- | ---: | ---: |
| Unitários | `tests/unit/` | 31 | 10 novos |
| Integração | `tests/integration/` | 11 | 5 novos |
| Funcionais | `tests/functional/` | 5 | 3 novos |
| E2E com Selenium | `tests/e2e/` | 6 | 2 novos |

Cenários cobertos:

- Criação de usuários.
- Validação de nome obrigatório.
- Bloqueio de nomes duplicados.
- Busca por ID.
- Atualização de nome e role.
- Atualização de status.
- Pontuação e cálculo de nível.
- Remoção de usuário.
- Promoção para admin.
- Desativação e reativação de conta.
- Rejeição de pontuação inválida.
- Fluxos completos de cadastro, listagem, atualização, promoção e exclusão.
- Testes E2E navegando pela tela real com Selenium.

Última validação local:

```text
53 passed
```

---

## Qualidade de Código

O projeto foi preparado para executar sem erros nos comandos obrigatórios da atividade:

```bash
black --check .
flake8 .
pytest
```

Ferramentas utilizadas:

- **Black** para padronização automática de formatação.
- **Flake8** para análise estática e verificação de estilo.
- **Pytest** para execução da suíte de testes.
- **Selenium** para testes de ponta a ponta no navegador.

---

## CI/CD

A pipeline automatizada está configurada em:

```text
.github/workflows/ci.yml
```

Ela é executada automaticamente em `push` e `pull_request` para a branch `main`.

Etapas da pipeline:

1. Baixa o código do repositório.
2. Configura Python 3.11.
3. Instala o Google Chrome para os testes E2E.
4. Instala as dependências com `pip install -r requirements.txt`.
5. Executa `black --check .`.
6. Executa `flake8 .`.
7. Executa `pytest`.

---

## Como Executar Localmente

### 1. Criar ambiente virtual

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

Linux/Mac:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Instalar dependências

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Rodar a aplicação

```bash
python run.py
```

Acesse:

```text
http://127.0.0.1:5000
```

### 4. Rodar testes e qualidade

```bash
black --check .
flake8 .
pytest
```

Observação: os testes E2E iniciam o servidor Flask automaticamente durante a execução do `pytest`, então não é necessário deixar `python run.py` aberto ao rodar a suíte.

---

## Entrega

Itens esperados para entrega da atividade:

- Projeto completo em `.zip`.
- Link do repositório Git.
- GitHub Actions configurado e executado.
- README com instruções de execução.
- Evidência de TDD descrita neste documento.
