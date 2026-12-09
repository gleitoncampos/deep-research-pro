# Deep Research Pro 4.0.0 — validação

Status: implementação e distribuição candidata, testes offline; qualidade de pesquisa live e isolamento multiagente ainda não certificados. Nenhuma execução paga, nenhuma delegação real, nenhuma instalação externa.

## Verificação local
Executar da raiz: `python -m unittest discover -s tests -v`. Testes utilizam fixtures sintéticas, sem rede. Os primeiros 70 testes foram reexecutados nesta retomada. A integração adiciona 8 testes (perfis, contratos de dados, links, rubrica, rejeição de claim omitido e retomada). Falhas RED observadas: `docs/VALIDATION.md` ausente, rubrica ausente, claim omitido aparecendo no corpo não rejeitado. Correções implementadas e suíte completa reexecutada; consultar `docs/OFFLINE-RESULTS.txt`.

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
