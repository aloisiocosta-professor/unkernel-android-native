# Registro de melhoria contínua

Este registro orienta mudanças futuras no projeto. Não representa treinamento
do modelo nem um agente que modifica código sozinho. Uma lição exige observação
e evidência; hipóteses permanecem identificadas como hipóteses.

## Ciclo

Observar → registrar evidência → propor correção → testar → revisar por PR →
integrar com autorização → conferir o resultado no ambiente de destino.

O workflow `Pipeline feedback` registra uma issue por workflow e branch quando
ocorre uma falha. Reincidências atualizam a mesma issue aberta. Ele usa apenas
metadados da execução; não baixa nem executa artefatos do workflow que falhou.
Não corrige código, não fecha issues automaticamente e não faz merge. Só começa
a operar após o arquivo chegar à branch padrão.

## Lições confirmadas em 24/12/2026

| Observação | Causa demonstrada | Correção e prevenção | Evidência |
|---|---|---|---|
| Runner não encontrou sdkmanager | Setup dependia de ferramenta ausente no PATH | Provisionar SDK explicitamente com action fixada por SHA | CI inicial 51650014588; build corrigido 51653609154 |
| Setup Android recusou tools | Pacote legado indisponível | Solicitar platform-tools explicitamente | CI 51653211721; build corrigido 51653609154 |
| cargo-audit 0.21.2 não leu a base atual | Parser incompatível com formato de um aviso RustSec | Usar versão compatível e toolchain própria da ferramenta | Security inicial 51650014578; corrigido 51653609035 |
| protected=true não indicou checks obrigatórios | Main protegida tinha contexts vazio | Exigir checks específicos e execução aplicável a todos antes da release | GET /branches/main e testes de check_release_source.py no commit 930c05b |
| Documentação dizia que nenhum APK havia sido gerado | Estado inicial não foi substituído após o build remoto | Distinguir histórico da verificação atual e atualizar o relatório ao verificar o resultado | Artefato do CI 51653609154 |

Execuções: https://github.com/aloisiocosta-professor/unkernel-android-native/actions

Referência dos resultados: commit `930c05bdbbaa95cf700b009ed453fd223cf3dd5c`.
CI, Security, CodeQL e Dependency review concluíram com sucesso nesse commit.
Isso não comprova teste físico, integração do executor ou boot Linux.

## Lições confirmadas em 25/12/2026

- O harness reutilizável usava um grupo de concorrência compartilhado entre
  execuções independentes em main. A revisão de #87 demonstrou a possibilidade
  de um candidato cancelar a verificação posterior ao merge. O commit
  `e0257b13554e571e56d3286163af21ee5b4b59cb` incluiu `github.workflow` no grupo.
  Harness 51797079237 e CI 51797079250 passaram; os nove workflows do PR passaram
  antes do merge. Isso verifica a configuração e as rotinas, sem alegar um teste
  simultâneo real de publicação e verificação posterior.
- Os PRs de dependências #16 e #17 atualizaram init/analyze isoladamente. Os
  jobs 160076177687 e 160076219458 falharam com incompatibilidade explícita entre
  CodeQL 3.39.7 e 4.39.7. Atualizações dessas etapas precisam ser agrupadas e
  verificadas juntas; a correção desses PRs ainda está pendente nas issues #85/#86.
- A confirmação de identidade do GitHub não comprova o salvamento de qualquer
  outra alteração. A primeira regra individual de main foi salva e verificada,
  mas o reforço para oito checks e a proteção de develop voltaram a exigir
  Confirm access. A confirmação posterior permitiu salvar e verificar os oito
  checks nas duas branches. O workflow integrou #88 como github-actions[bot]
  no run 51798795123 e disparou a verificação 51798839909. Conferir cada regra
  e os checks efetivamente exigidos.

## Registro de uma nova lição

Descrever problema e impacto, execução/commit, causa comprovada ou hipótese,
correção, regressão relevante, resultado observado e limite restante. Uma
correção proposta não vira lição confirmada antes da verificação.

## Limites atuais

Ainda pendem configuração completa dos checks de branch e ambiente de release,
chave de assinatura, teste no aparelho e integração do executor. Issues #11 e
#20 acompanham distribuição e administração. Uma aprovação de autenticação não
equivale à confirmação de todas essas configurações.
