# Harness, loop e grafo de engenharia

Primeiro incremento de implementação: Refs #36, #37, #38 e plano #22. Não encerra essas issues e não implementa Linux no APK.

## O que foi implementado

O **harness** executa verificações conhecidas em processos isolados e produz relatório JSON, resumo Markdown e grafo JSON. Usa Python 3.11+ e biblioteca padrão, em Linux/POSIX, sem serviços pagos, instalação ou modelo externo. Saída e variáveis de ambiente dos processos não são gravadas nos relatórios; eles contêm metadados, resultados, hashes das entradas e ambiente básico.

O **loop de engenharia** executa, observa e registra. Uma verificação que falha pode ser repetida apenas para diagnóstico, no máximo três tentativas. Falha seguida de sucesso é `flaky` e mantém o resultado geral reprovado. Tempo excedido e comando indisponível não viram aprovação. O executor encerra o grupo de processos ao terminar. O loop não altera código, instala dependências, cria agentes ou tenta corrigir automaticamente sem revisão. Correções continuam em PRs vinculados às issues, orientadas pelo relatório e por regressões reproduzíveis.

O **grafo de engenharia** combina `docs/planning/issue-index.json`, dependências por chave das novas tarefas, `scripts/harness/dependencies.json` para as originais e pré-requisitos das versões. Rejeita ciclos, tarefas duplicadas/órfãs, dependência desconhecida, versão futura e ausência de requisitos/testes/fontes. A fronteira topológica indica apenas ausência de dependência no plano, não aceite nem estado atual do GitHub. Todas as tarefas saem com aceite `not_verified`.

## Executar

Na raiz do repositório:

```bash
python3 -m scripts.harness.suite
python3 -m scripts.harness.run --attempts 2 --output /tmp/unkernel-harness-run-001
```

Escolher diretório novo/vazio para cada execução. O programa recusa sobrescrever evidências. Sem `--commit`, o relatório identifica `worktree`; no Actions, o workflow fornece e faz checkout do SHA completo do head do PR. O campo é uma identidade informada pelo chamador, não uma prova criptográfica ou atestado de proveniência.

Artefatos: `report.json`, `report.md`, `graph.json`. O grafo pode não existir se o plano estiver ilegível/inválido; nesse caso o relatório de falha ainda é emitido. O perfil atual é `harness`: testa somente esta infraestrutura. Não declara Rust, JNI, APK, boot Linux ou hardware aprovados. Novos perfis exigem comandos fixados no código revisado, limites, testes e classificação de evidência; argumentos externos não definem comandos executáveis.

## Evidência do APK

`scripts/harness/evidence.py` fornece validação local de consistência: todos os IDs obrigatórios aparecem uma vez, requisitos/níveis/issues coincidem, resultados são `passed`, commit/versão/hash correspondem aos bytes exatos e testes físicos informam perfil e execução física. Rejeita skip, flaky, mock/emulador como físico, resultado de outro candidato, perfil ausente e evidência sem referência. O conjunto obrigatório deve vir de fonte revisada, selecionada pelo chamador confiável.

**Consistência não autentica veracidade.** Um JSON pode conter alegações falsas. Essa biblioteca sempre devolve `release_authorized: false`; não verifica identidade do aparelho, resultado real, assinatura do APK, aprovação humana, proteção de branch ou estado remoto. Os testes usam bytes sintéticos, nunca um APK ou aparelho real. A proposta de [automação de release](RELEASE_AUTOMATION.md) integra essa biblioteca com verificações autenticadas e assinatura/atestado. Sua operação de produção e qualificação física continuam pendentes em #37.

## Integração e acompanhamento

`Engineering harness` roda em PRs, manualmente e como workflow reutilizável. Usa permissões de leitura, checkout e upload fixados por SHA, sem secrets e sem publicação. Persiste relatórios por 90 dias, sujeito à política do repositório; retenção permanente em release versionada e coleta física ainda pertencem a #38/#37. A configuração como check obrigatório depende de revisão e administração, não foi aplicada por esse arquivo.

Os workflows de CI, Rust/JNI/Android, segurança e feedback já propostos em #19/#21 continuam separados. O harness não elimina nem aprova esses checks. Este incremento foi empilhado sobre o plano #79; não inclui código dos outros PRs. Aguardar integração autorizada antes de acoplar os workflows e expandir o perfil para testes do aplicativo.

Próximas dependências: auditoria de baseline/código em #36; schema e requisitos versionados por candidato, aprovação autenticada e publicação sem rebuild em #37; coleta física e preservação permanente em #38. Registrar impedimentos como bloqueios, sem fechar issues por teste simulado.
