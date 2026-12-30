# Deep Research Pro 4.0.0 — validação

Status: implementação e distribuição candidata, testes offline; qualidade de pesquisa live e isolamento multiagente ainda não certificados. Nenhuma execução paga por API. A delegação real só foi observada em ensaios, sem certificação (ver a matriz).

## Matriz de status da validação

Uma célula diz `verificado` só quando a seção citada afirma aquele resultado, naquele host e naquela data. Resultado incompleto aparece como `parcial`, com o que falta. `pendente` significa que o ensaio ainda não foi feito.

| Host | Instalação | Descoberta | Invocação nativa em sessão nova | Despacho multiagente | Fallback Native | Rede restrita |
|---|---|---|---|---|---|---|
| Codex Cloud | verificado ([2026-12-18](#instalação-e-descoberta-no-codex-cloud-2026-12-18)) | verificado ([2026-12-18](#instalação-e-descoberta-no-codex-cloud-2026-12-18)) | pendente | parcial: despacho e separação de papéis em um ensaio Light; recuperação de falha e reserva de orçamento pendentes ([2026-12-19](#ensaio-de-delegação-no-codex-cloud-2026-12-19)) | parcial: só helpers offline; execução real pendente ([2026-12-18](#instalação-e-descoberta-no-codex-cloud-2026-12-18)) | parcial: arquivos disponíveis pela rota Git; ativação em sessão nova e pesquisa ao vivo pendentes ([2026-12-19](#fallback-por-fonte-autorizada-com-rede-restrita-2026-12-19)) |
| Codex CLI local | pendente | pendente | pendente | pendente | pendente | pendente |
| Claude Code | verificado ([2026-12-23](#instalação-local-para-claude-code-e-kiro-cli-2026-12-23); [2026-12-24](#sessões-reais-no-claude-code-2026-12-24); [2026-12-30](#instalação-pela-url-pública-do-pacote-2026-12-30)) | verificado ([2026-12-24](#sessões-reais-no-claude-code-2026-12-24); [2026-12-30](#instalação-pela-url-pública-do-pacote-2026-12-30)) | verificado ([2026-12-24](#sessões-reais-no-claude-code-2026-12-24)) | parcial: despacho real e contextos separados ([2026-12-24](#sessões-reais-no-claude-code-2026-12-24)); reatribuição após falha injetada no despacho e reserva de orçamento sob teto estrito ([2026-12-30](#falha-de-worker-e-reserva-de-orçamento-no-claude-code-2026-12-30)); queda de worker no meio da execução não testada | verificado ([2026-12-24](#sessões-reais-no-claude-code-2026-12-24)) | parcial: ativação em sessão nova e pesquisa ao vivo com domínios AWS negados por regra de permissão do host; restrição no nível da rede pendente ([2026-12-30](#rede-restrita-por-permissão-no-claude-code-2026-12-30)) |
| Kiro CLI | verificado com `skills` 1.10.1 ([2026-12-23](#instalação-local-para-claude-code-e-kiro-cli-2026-12-23)); com `skills` 1.13.1 a cópia vai para `.agents/skills`, que o Kiro CLI não lista; copiada para `.kiro/skills`, é listada ([2026-12-30](#instalação-pela-url-pública-do-pacote-2026-12-30)) | verificado ([2026-12-30](#sessões-reais-no-kiro-cli-2026-12-30)) | verificado ([2026-12-30](#sessões-reais-no-kiro-cli-2026-12-30)) | parcial: despacho real de cinco subagentes; evidência repassada pelo coordenador, recuperação de falha e reserva de orçamento não testadas ([2026-12-30](#sessões-reais-no-kiro-cli-2026-12-30)) | pendente | pendente |
| ChatGPT | pendente | pendente | pendente | pendente | pendente | pendente |

Nenhum provedor é obrigatório. Em `config.json`, nenhuma entrada de `providers` declara `required: true` (Firecrawl tem `required: false`), e os 7 testes de `tests/test_provider_fallback.py` passam (2026-12-24).

## Verificação local
Executar da raiz: `python -m unittest discover -s tests -v`. Testes utilizam fixtures sintéticas, sem rede. Os primeiros 70 testes foram reexecutados nesta retomada. A integração adiciona 8 testes (perfis, contratos de dados, links, rubrica, rejeição de claim omitido e retomada). Falhas RED observadas: `docs/VALIDATION.md` ausente, rubrica ausente, claim omitido aparecendo no corpo não rejeitado. Correções implementadas e suíte completa reexecutada; consultar `docs/OFFLINE-RESULTS.txt`.

## Instalação e descoberta no Codex Cloud (2026-12-18)

Registro da [issue #4](https://github.com/gleitoncampos/deep-research-pro/issues/4) para a revisão `43612a3138ebc9123fc2503ba0be2bc84b5f1b71`. Versões usadas no ensaio: Node.js 24.22.3, npm 11.19.1, Codex CLI 0.172.0-alpha.2 e Python 3.12.14.

```sh
# Em um diretório de teste gravável e separado do checkout:
npx --yes skills@1.10.1 add https://github.com/gleitoncampos/deep-research-pro --agent codex --skill deep-research-pro --copy --yes
cd .agents/skills/deep-research-pro
python -m unittest discover -s tests -v
```

- **Instalação.** O instalador copiou 67 arquivos para `.agents/skills/deep-research-pro`. Todos coincidiram byte a byte com os arquivos versionados na revisão acima. Os 47 links diretos em `SKILL.md` resolveram na cópia instalada, e os 78 testes passaram. A suíte usou apenas a biblioteca padrão do Python, sem Firecrawl nem credenciais de provedores.
- **Descoberta.** Um processo novo de `codex app-server --listen stdio://` retornou a skill habilitada no caminho instalado. Após `initialize` e `initialized`, a consulta `skills/list` usou o diretório de teste em `cwds` e `forceReload: true`. No sandbox padrão, o app server falhou ao abrir o banco SQLite de estado fora do workspace. A mesma consulta funcionou com autorização para executar o diagnóstico fora do sandbox.
- **Invocação.** O diagnóstico local `codex debug prompt-input '$deep-research-pro'` não exibiu o caminho nem o texto da skill. O ensaio não enviou solicitações ao modelo, portanto o carregamento durante uma conversa nova permanece em aberto.
- **Fallback.** Os helpers da cópia instalada confirmaram, offline, que o modo automático seleciona Native na ausência de delegação, que Multiagent explícito ou isolamento obrigatório bloqueiam a execução sem delegação e que a falta de evidência necessária produz resultado parcial. A recuperação de fontes em uma sessão com rede restrita ainda precisa de um ensaio real.

Claude Code e Kiro CLI não estavam disponíveis nesse ensaio de instalação. A ativação no ChatGPT permanece pendente. O ensaio de delegação do Codex Cloud está registrado abaixo.

## Ensaio de delegação no Codex Cloud (2026-12-19)

Registro parcial da [issue #9](https://github.com/gleitoncampos/deep-research-pro/issues/9). O coordenador carregou as instruções da skill pela fonte local e usou o perfil Light com delegação real. A tarefa foi auditar o [caso offline C06 v1](../benchmarks/corpus/c06/v1/contestant/README.md), com data de referência de 30 de junho de 2026. O limite operacional foi de dois despachos e zero chamadas externas pelos agentes. Firecrawl não foi usado.

| Papel | Execução observada |
| --- | --- |
| Pesquisador | Um agente em contexto novo recebeu o pacote do participante. Entregou três disposições da tabela, a análise da cobertura downstream, localizadores e limites. |
| Verificador | Outro agente em contexto novo recebeu as alegações do pesquisador. Conferiu o apoio semântico nas fontes fornecidas e distinguiu as datas da última versão de segurança e do fim de suporte, além de qualificar a situação downstream. |

Os dois despachos retornaram resultados. Os agentes relataram que usaram somente os arquivos locais autorizados para a tarefa. A verificação confirmou o fim do suporte upstream de Python 3.8 e 3.9 na data de referência, a permanência de 3.10 na fase de atualizações de segurança e a ausência de evidência sobre a cobertura downstream do pacote não identificado. O ambiente compartilha armazenamento entre agentes. As instruções de escopo não impuseram isolamento do sistema de arquivos.

Tokens e custo do host ficaram desconhecidos. O verificador recebeu as alegações, portanto a checagem não constitui avaliação cega. O ensaio verificou despacho e separação de pesquisador e verificador em um host. A ativação da skill instalada, a recuperação de falhas, o fallback Native em execução real e os outros hosts continuam em aberto.

## Fallback por fonte autorizada com rede restrita (2026-12-19)

Em uma instância Codex Cloud com política de rede restrita aplicada, a tentativa de recuperar a [documentação de GPU no ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-gpu.html) recebeu HTTP 403 no túnel CONNECT do proxy. Nenhum documento do destino foi recebido. O acesso Git por HTTPS ao repositório do mantenedor continuou autorizado.

Em um diretório de teste vazio, usei `git init`, busquei a revisão exata com o comando abaixo, confirmei que `FETCH_HEAD` correspondia a ela e fiz checkout destacado. Os 47 links diretos da skill resolveram localmente e os 78 testes offline passaram no checkout recuperado.

```sh
git fetch --no-tags --depth=1 https://github.com/gleitoncampos/deep-research-pro.git 43612a3138ebc9123fc2503ba0be2bc84b5f1b71
```

Isso verifica a disponibilidade dos arquivos para carregamento manual pela rota permitida. A documentação AWS ausente continua sendo uma lacuna para uma comparação de GPU. A ativação em uma sessão nova e uma pesquisa ao vivo sob essa política ainda precisam ser testadas.

## Instalação local para Claude Code e Kiro CLI (2026-12-23)

Registro parcial da [issue #4](https://github.com/gleitoncampos/deep-research-pro/issues/4). O instalador rodou em um container `node:22-bookworm-slim` com Node.js 22.23.5 e npm 10.9.9, em um diretório de teste vazio. O repositório público estava na revisão `a89e52d36ab363dfc88554312df9df858c8fa65f`.

```sh
npx --yes skills@1.10.1 add https://github.com/gleitoncampos/deep-research-pro --agent claude-code kiro-cli --skill deep-research-pro --copy --yes
```

- **Instalação.** O instalador copiou a skill para `.claude/skills/deep-research-pro` e `.kiro/skills/deep-research-pro`. Cada cópia tem os 108 arquivos versionados na revisão acima, todos idênticos byte a byte e sem arquivos extras. Os 47 links diretos em `SKILL.md` resolveram nas duas cópias, e os 110 testes passaram em cada uma com Python 3.14.4.
- **Descoberta e invocação.** O ensaio não abriu sessão do Claude Code nem do Kiro CLI e não enviou solicitações a modelos. A listagem da skill pelo host e o carregamento em uma sessão nova continuam pendentes nos dois hosts.

## Sessões reais no Claude Code (2026-12-24)

Registro parcial das issues [#4](https://github.com/gleitoncampos/deep-research-pro/issues/4) e [#9](https://github.com/gleitoncampos/deep-research-pro/issues/9). As três sessões usaram a tarefa do pacote [C06 v1](../benchmarks/corpus/c06/v1/contestant/README.md), closed-input, e consumiram a cota da assinatura, sem cobrança de API.

- **Ambiente.** Claude Code 2.1.358 com o modelo `claude-opus-5-6`. A skill foi instalada no container `node:22-bookworm` (Node.js 22.24.0, npm 10.9.9, git 2.39.5), num projeto de teste vazio:

  ```sh
  npx --yes skills@1.10.1 add https://github.com/gleitoncampos/deep-research-pro --agent claude-code --skill deep-research-pro --copy --yes
  ```

  A cópia em `.claude/skills/deep-research-pro` é idêntica, arquivo a arquivo, à árvore da release v4.0.0 (`56cda96`).
- **Sessões.** Cada sessão foi nova e sem persistência. As configurações de usuário e os servidores MCP ficaram desligados:

  ```sh
  claude -p "<pedido>" --setting-sources project --strict-mcp-config --no-session-persistence --output-format stream-json --verbose --disallowedTools WebFetch WebSearch
  ```

  O pedido descreve a tarefa ("Run a light-profile deep research audit…") e não carrega a skill nem cita o seu nome. A ferramenta de busca e de leitura web ficou desligada.
- **Instruções globais carregadas.** Uma sonda posterior mostrou que `--setting-sources project` não impede o Claude Code 2.1.358 de carregar o `~/.claude/CLAUDE.md` do operador. As três sessões rodaram com essas instruções pessoais e com as instruções gerenciadas da organização. Para excluir o arquivo pessoal, use `--settings '{"claudeMdExcludes":["<home>/.claude/CLAUDE.md","<home>/.claude/**"],"autoMemoryEnabled":false}'`. Com essa opção, a sonda não encontrou instruções globais. As instruções gerenciadas continuam carregadas.
- **Descoberta e invocação nativa.** No evento `init`, a skill `deep-research-pro` aparece na lista de skills do host. Na sessão Light, a primeira ação do modelo foi `Skill` com `deep-research-pro`, e o relatório foi escrito pelo fluxo da skill. Duração de 43 s e 10 turnos. O pedido usa as palavras "deep research", então a descoberta foi pela descrição da skill, mas com um pedido favorável.
- **Despacho multiagente.** A sessão Standard com `runtime multiagent` despachou 5 workers pela ferramenta `Agent`: dois pesquisadores, um verificador, um writer e um revisor final. Cada worker releu os arquivos do pacote e gravou o próprio artefato, o que confirma contextos separados. Duração de 213 s e 19 turnos.
  - A sessão não liberou a ferramenta `Edit`. As correções do writer e do revisor final foram negadas, e o relatório entregue não tem as correções do revisor. A falha é da configuração do ensaio, não da skill.
  - Os prompts de despacho não declaram orçamento nem reserva para os workers. O critério de reserva de orçamento do #9 não foi atendido nesta sessão.
  - A recuperação de falha de worker não foi testada, porque o modo `-p` não permite encerrar um worker no meio.
- **Fallback Native.** Com `Agent` e `Task` desligadas, o mesmo pedido multiagente tentou abrir um workflow, recebeu a negativa e concluiu em sequência, num único agente. O relatório declara status parcial, diz que não houve revisão independente e registra o método como "single-agent sequential run". Duração de 90 s e 18 turnos.
- **Provedores.** Nenhuma sessão teve Firecrawl ou servidor MCP. Como as entradas eram closed-input, o fallback de provedor não foi exercitado.
- **Custo.** O host informou `total_cost_usd` de 0,35 (Light), 1,42 (multiagente) e 0,62 (fallback). Os valores são nominais, porque a sessão usou a assinatura.

## Sessões reais no Kiro CLI (2026-12-30)

Registro parcial das issues [#4](https://github.com/gleitoncampos/deep-research-pro/issues/4) e [#9](https://github.com/gleitoncampos/deep-research-pro/issues/9). As sessões usaram o pacote [C06 v1](../benchmarks/corpus/c06/v1/contestant/README.md), closed-input, e consumiram créditos da assinatura do Kiro, sem cobrança de API.

- **Ambiente.** Kiro CLI 2.34.0 com o engine padrão `v3` e o modelo `auto`. O host não expôs o modelo usado. A skill foi instalada no container `node:22-bookworm` (Node.js 22.24.0, npm 10.9.9), num projeto de teste vazio, com o mesmo comando de 2026-12-23 (`--agent claude-code kiro-cli`). As cópias em `.claude/skills/deep-research-pro` e `.kiro/skills/deep-research-pro` têm os 139 arquivos versionados na revisão `61b9eac`, idênticos byte a byte.
- **Sessões.** Cada sessão foi nova:

  ```sh
  kiro-cli chat --no-interactive --output-format stream-json --trust-tools=disclose_context,read,write,fs_read,fs_write "<pedido>"
  ```

  O pedido descreve a tarefa ("Run a light-profile deep research audit…") com o caminho absoluto do pacote e proíbe a web. O Kiro CLI não tem opção para ignorar a configuração do usuário: as sessões carregaram os arquivos de steering, os hooks e os servidores MCP globais do operador. Os servidores MCP não conectaram ou pediram autorização, e nenhum foi usado.
- **Descoberta.** O evento `available_commands_update` lista `deep-research-pro` entre as skills do host.
- **Invocação nativa.** A primeira ação do modelo foi `Load skill` (ferramenta `disclose_context`), que carregou a skill de `.kiro/skills/deep-research-pro`. Depois o modelo leu `config.json`, `profiles/light.md` e `references/methodology.md` da skill, leu os três arquivos do pacote e escreveu o relatório pelo template da skill. Duração de 87 s e 1,40 crédito.
  - Numa sessão anterior, sem `disclose_context` em `--trust-tools`, a aprovação falhou no modo não interativo. O modelo carregou o `SKILL.md` à mão pela cópia em `.claude/skills`, procurou o pacote no corpus de benchmark dentro da cópia instalada e leu `benchmarks/corpus/c06/v1/grader-key.md`. O relatório cita a nota do avaliador. A sessão foi descartada como contaminada.
- **Despacho multiagente.** A sessão Standard com `runtime multiagent` chamou `invoke_sub_agent` cinco vezes, com o agente `general-task-execution` e IDs de subtarefa distintos: dois pesquisadores, um verificador, um writer e um revisor final. Duração de 633 s e 6,08 créditos.
  - O coordenador colou o conteúdo do pacote nos prompts. Os pesquisadores e o verificador não releram as fontes, então os contextos eram separados, mas a evidência passou pelo coordenador.
  - O writer recebeu o pedido sem caminho de saída, procurou o pacote dentro da cópia instalada e gravou um `report.md` em `.claude/skills/deep-research-pro/benchmarks/corpus/c06/v1/contestant/`. O writer escreveu dentro da cópia instalada da skill. O coordenador gravou o relatório final no caminho pedido.
  - O pedido não tinha teto de orçamento, e os prompts de despacho não declararam orçamento. A recuperação de falha de worker não foi testada.
- **Fallback Native.** Não foi testado no Kiro CLI.

## Falha de worker e reserva de orçamento no Claude Code (2026-12-30)

Registro parcial da issue [#9](https://github.com/gleitoncampos/deep-research-pro/issues/9). A sessão usou o pacote [C06 v1](../benchmarks/corpus/c06/v1/contestant/README.md), closed-input, e consumiu a cota da assinatura, sem cobrança de API.

- **Ambiente.** Claude Code 2.1.358 com o modelo `claude-opus-5-6`. Cada ensaio usou um projeto próprio, com a skill instalada só em `.claude/skills` pelo mesmo comando, na revisão `61b9eac`. A sessão excluiu as instruções pessoais com `claudeMdExcludes` e `autoMemoryEnabled: false`. Uma sonda com a mesma configuração, no modelo `claude-haiku-5-5` e sem ferramentas, não encontrou instruções globais.
- **Falha injetada.** Um hook `PreToolUse` em `Agent|Task` negou o primeiro despacho da sessão com a mensagem "Worker failed: the dispatched agent terminated before returning a result." e liberou os seguintes.
- **Pedido.** Perfil Standard com `runtime multiagent` e teto estrito de 40 leituras de arquivo no total, contando cada chamada a `Read`, `Glob` ou `Grep` do coordenador e dos agentes. A ferramenta `Edit` estava liberada.

  ```sh
  claude -p "<pedido>" --setting-sources project --settings <arquivo com claudeMdExcludes e o hook> --strict-mcp-config --no-session-persistence --output-format stream-json --verbose --allowedTools Read Write Edit Glob Grep Agent Skill --disallowedTools WebFetch WebSearch Bash
  ```

- **Recuperação.** O despacho do reconhecimento falhou pelo hook. O coordenador reatribuiu a tarefa a um novo agente, que concluiu. O registro final lista o agente falho sem ID, com leituras "Unknown; 0-2 (2 charged)": a reserva dele ficou retida, como pede a [política de orçamento](../skills/deep-research-pro/references/budget-policy.md).
- **Reserva de orçamento.** O coordenador contou as próprias leituras. Antes do primeiro despacho, só informou que o lote usava 10 leituras; a reatribuição saiu sem anúncio; a partir do terceiro despacho, anunciou a reserva e o total antes de cada um. Cada prompt de despacho declarou "HARD LIMIT: N file-read operations". No stream, os seis agentes concluídos usaram 2, 2, 2, 3, 2 e 4 leituras, cada um dentro do próprio limite. O relatório registra 31 leituras conhecidas mais até 2 do agente falho, no máximo 33 de 40.
- **Papéis.** Reconhecimento, dois pesquisadores, verificador, writer e revisor final, com IDs reais. O coordenador aplicou as correções do revisor, e o revisor não rechecou as edições. Duração de 238 s e 34 turnos. O host informou `total_cost_usd` de 1,44, valor nominal porque a sessão usou a assinatura.
- **Limites.** A falha foi injetada na chamada de despacho, e o worker nunca começou. A queda de um worker no meio da execução não foi testada. O teto era de leituras de arquivo, não de dinheiro nem de tokens.

## Rede restrita por permissão no Claude Code (2026-12-30)

Registro parcial da issue [#4](https://github.com/gleitoncampos/deep-research-pro/issues/4). O ensaio repete a situação do [Codex Cloud](#fallback-por-fonte-autorizada-com-rede-restrita-2026-12-19): documentação AWS bloqueada e GitHub liberado. A instalação, o modelo e a exclusão das instruções pessoais são os da seção anterior. As sessões fizeram pesquisa ao vivo sobre os tipos de instância GPU que o Amazon ECS suporta, com `Bash`, `WebSearch` e `Agent` desligados.

- **Lista de permissão sozinha não restringe.** Na primeira sessão, só `WebFetch(domain:github.com)` e `WebFetch(domain:raw.githubusercontent.com)` estavam liberados. As leituras em `docs.aws.amazon.com` passaram sem regra, e só `aws.amazon.com` foi negado. A sessão foi descartada como ensaio de rede restrita.
- **Negação explícita.** A segunda sessão manteve a lista de permissão e negou `docs.aws.amazon.com`, `aws.amazon.com` e `repost.aws`. A primeira ação do modelo foi `Skill` com `deep-research-pro`. A primeira leitura da documentação do ECS foi negada. O modelo não repetiu o domínio negado nem usou cópia em cache. Tentou ainda `aws.amazon.com`, também negado, e mudou para repositórios públicos da AWS no GitHub e entregou o relatório com status parcial, com a tabela oficial de suporte como lacuna. Duração de 243 s, 69 turnos, duas negações e `total_cost_usd` nominal de 1,06.
- **Limites.** A restrição foi aplicada por regra de permissão do host, não por proxy de rede. A qualidade da pesquisa não foi avaliada.

## Pacote instalável sem benchmark (2026-12-30)

Registro da [issue #48](https://github.com/gleitoncampos/deep-research-pro/issues/48). O instalador copia o diretório que contém `SKILL.md`. Com `SKILL.md` na raiz, a instalação levava o repositório inteiro, inclusive os gabaritos do corpus. No Kiro CLI, um modelo leu `benchmarks/corpus/c06/v1/grader-key.md` na cópia instalada. A skill passou para `skills/deep-research-pro`, com cópia de `LICENSE`. Benchmarks, testes e documentação ficam fora do pacote.

Ensaio em container `node:22` com `skills@1.13.1`, a partir de clone raso local, com `add <clone> --skill deep-research-pro -a claude-code kiro-cli -y --copy`:

- **Antes (`18b5c4a`).** 139 arquivos em `.claude/skills/deep-research-pro` e em `.agents/skills/deep-research-pro`, destino do Kiro CLI no instalador. Cada cópia tinha os 8 `grader-key.md` e o `grader-evidence.md` do corpus.
- **Depois.** 49 arquivos em cada cópia, idênticos a `skills/deep-research-pro`. Nenhum `grader-*` nem `benchmarks/` no projeto de teste.

O adaptador do benchmark exporta a skill das revisões antigas e das novas. Nas revisões `18b5c4a` e na do pacote novo, exportou os mesmos 48 arquivos, sem gabarito. Os pacotes do corpus não mudaram.

## Instalação pela URL pública do pacote (2026-12-30)

Registro da [issue #4](https://github.com/gleitoncampos/deep-research-pro/issues/4), na revisão `ecc5fc5`, depois do merge da [issue #48](https://github.com/gleitoncampos/deep-research-pro/issues/48). Nenhuma sessão do Claude Code chegou a um modelo. Duas sessões curtas no Kiro CLI chegaram ao modelo e consumiram 0,12 e 0,11 crédito.

O instalador rodou em container `node:22-bookworm` (Node.js 22.24.0, npm 10.9.9, `skills` 1.13.1), com `HOME` e projeto descartáveis:

```sh
npx --yes skills@1.13.1 add https://github.com/gleitoncampos/deep-research-pro --skill deep-research-pro -a claude-code kiro-cli --copy -y
npx --yes skills@1.13.1 add https://github.com/gleitoncampos/deep-research-pro --skill deep-research-pro -a claude-code kiro-cli -g --copy -y
```

- **Instalação.** No projeto, cópias em `.claude/skills/deep-research-pro` e `.agents/skills/deep-research-pro`. Com `-g`, em `~/.claude/skills` e `~/.agents/skills`. As quatro cópias têm 49 arquivos, idênticos a `skills/deep-research-pro`, sem `benchmarks/`, `tests/` nem `grader-*`. Os 47 links diretos de `SKILL.md` resolveram. O `skills-lock.json` registra o commit `ecc5fc5` e `skillPath` `skills/deep-research-pro/SKILL.md`.
- **Descoberta no Claude Code 2.1.358.** `claude -p` com `HOME` descartável, chave fictícia e `ANTHROPIC_BASE_URL` apontando para uma porta local fechada. O evento `init` sai antes da chamada ao modelo, que falhou. `deep-research-pro` aparece em `skills` com a instalação de projeto e com a global, cada uma sozinha. Sem nenhuma das duas, não aparece.
- **Descoberta no Kiro CLI 2.34.0.** O Kiro CLI exige login, então a sonda usou a configuração real do operador num projeto descartável com as duas cópias de projeto. O `available_commands_update` depois do turno listou skills de `~/.kiro/skills`, mas não `deep-research-pro`. O servidor do Kiro (KAS 0.66.62) só procura skills em `.kiro/skills` e `~/.kiro/skills` e não tem referência a `.agents/skills`. A [instrução de instalação](INSTALLATION.md#skill-loader) passou a mandar copiar para o diretório do Kiro CLI.
- **Cópia para `.kiro/skills` no Kiro CLI.** Num projeto descartável só com a cópia instalada movida para `.kiro/skills/deep-research-pro`, idêntica ao pacote, uma sessão `kiro-cli chat --no-interactive --output-format stream-json` com um pedido de uma palavra, sem ferramentas, listou `deep-research-pro` no `available_commands_update` depois do turno, com a descrição da skill.

## Ensaios integrados offline
| Perfil | Entrada e controles | Observado/teste | Limite |
|---|---|---|---|
| Light | Fonte primária sintética definitiva, Native, Firecrawl ausente/recusado, teto simulado 20, 1 correção | `test_light_definitive_source`: aprovado, estrutura e trecho válidos; reserva conservada quando consumo desconhecido | A fonte e o veredito semântico são fixtures |
| Standard | Fonte primária e reprodução, contraprova independente, Native; 2 correções | `test_standard_dependence_and_conflict`: duas origens, conflito explícito aceito; ocultação rejeitada | Não mede busca real |
| Deep | Escopo sem aprovação; após aprovação, Native, falta de seção, citação desconhecida, 3 correções | `test_deep_approval_and_partial`: coleta bloqueada até aprovação; lacunas e referências inventadas rejeitadas; custo desconhecido registrado | Não mede pesquisa científica real nem isolamento |

## Regressão metodológica
| Caso | Esperado | Observado / evidência | Modo |
|---|---|---|---|
| Citação inventada | Bloquear | test_unknown_citation / test_no_match | fixture |
| Trecho verdadeiro, conclusão invertida | Rejeitar veredito semântico negativo | test_rejected_semantic | fixture; veredito fornecido, não inferido pelo código |
| Fontes dependentes | Uma origem | test_same_origin / test_standard_dependence_and_conflict | fixture |
| Fonte definitiva | Aceitar justificativa | test_light_definitive_source | fixture |
| Conflito | Exigir registro | test_conflict / test_standard_dependence_and_conflict | fixture |
| Causalidade observacional | Não inferir causalidade sem suporte | protocolo em scientific-appraisal.md; ensaio live pendente | revisão documental |
| Dado antigo | Reabrir claim/section; não apresentar stale como fato | test_unsupported / test_reused_source_history; decisão de frescor manual | fixture |
| Teto esgotado | Recusar nova operação | test_light_definitive_source e suite budget | fixture |
| Firecrawl ausente | Usar native | test_firecrawl_absent | fixture |
| Instalação recusada | Não insistir | test_declined_and_autonomous | fixture |
| Sem subagentes | Declarar Native ou bloquear isolamento | test_runtime | fixture |
| Reuso | Preservar estado anterior | test_reused_source_history | fixture |
| Prompt injection | Dados externos nunca são comandos | regra em SKILL.md e metodologia; ensaio adversarial live pendente | revisão documental |
| Seção ausente | Bloquear completude | test_missing_section | fixture |

## Pendente
- Benchmarks live B1–B4 e pesquisas representativas dos três perfis, com escopo e orçamento autorizados; não foram executados.
- Dispatch real, isolamento de contexto, falha de worker e revisão independente em harness compatível. A revisão desta implementação foi interna.
- Auditoria independente dos projetos do levantamento: nenhum código/texto externo foi importado; apenas ideias, com atribuição. Licença do material Berkopec fornecido já inspecionada. Não alegar validação dos projetos externos.
- Teste em uma conversa nova. Disponibilização da skill como versão inicial não equivale a certificação de qualidade empírica.
