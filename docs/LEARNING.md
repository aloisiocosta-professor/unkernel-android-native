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

## Registro de uma nova lição

Descrever problema e impacto, execução/commit, causa comprovada ou hipótese,
correção, regressão relevante, resultado observado e limite restante. Uma
correção proposta não vira lição confirmada antes da verificação.

## Limites atuais

Ainda pendem configuração completa dos checks de branch e ambiente de release,
chave de assinatura, teste no aparelho e integração do executor. Issues #11 e
#20 acompanham distribuição e administração. Uma aprovação de autenticação não
equivale à confirmação de todas essas configurações.
