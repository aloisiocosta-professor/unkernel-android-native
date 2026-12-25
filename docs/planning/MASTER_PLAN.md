# Plano mestre do aplicativo Android

Planejamento de 24/12/2026. [Issue mestre #22](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/22) · [Project](https://github.com/users/aloisiocosta-professor/projects/9).

## Objetivo e limite da entrega

Entregar interface Android nativa, hospedeiro Rust/JNI, executor WebAssembly incorporado e adaptação dos serviços do unkernel. A v1.0.0 exige paridade de comportamento com todas as capacidades estáveis da baseline nos perfis Android aprovados. A equivalência é funcional: APIs web ganham contratos nativos; não basta compilar o módulo, abrir um terminal fictício ou encapsular o site.

Baseline de referência: [`pithings/unkernel@0dbb368c2a11c609a415c4dba2f379e6925e1df6`](https://github.com/pithings/unkernel/tree/0dbb368c2a11c609a415c4dba2f379e6925e1df6). Foram consultados README, opções do SDK, snapshots, gráficos e estado experimental selecionado. Não houve leitura integral do código. A matriz é um inventário inicial rastreável; a auditoria de código em #36 deve detectar omissões e atualizar escopo e testes antes da implementação correspondente.

O módulo da prova atual veio da release `v0.3.0-261211-8c60aa6`, commit `8c60aa603a3e57e385b2abc7217702faf9a6cf81`. Não presumir que ele implementa tudo descrito pela baseline posterior. #36 exige conciliar kernel, SDK, imagens, licenças e dispositivos. Trocar a baseline exige revisão de impacto e regressão, sem ampliar silenciosamente o compromisso.

## Estado observado

O APK atual é diagnóstico Rust/JNI, compilado em CI e sem boot Linux ou validação física. PR #19 contém infraestrutura; PR #21 contém prova parcial de compatibilidade do executor. Ambos aguardavam integração na data deste plano. A prova de JSPI/imports não comprova execução do kernel no Android. O workflow de release atual não implementa o gate completo de evidências por issue: esse trabalho está em #37. Não interpretar a política planejada como proteção já aplicada.

## Arquitetura e decisões

- Interface Android nativa: terminal/desktop, janelas, acessibilidade, permissões e ciclo de vida.
- Hospedeiro Rust: contratos com executor, armazenamento, rede, dispositivos, filas e limites. JNI delimita a comunicação com Android; nenhuma API deve bloquear a thread da interface.
- Executor embutido: validar memória compartilhada, troca de tarefas, imports, JSPI/continuações ou mecanismo equivalente demonstrado com o kernel real. A escolha permanece bloqueada por #2 até evidência suficiente.
- Kernel e programas convidados: preservar Linux e seus dispositivos/ABI documentados. APK executa no sandbox Android; não ganha privilégios do kernel do telefone.
- Assembly AArch64 só entra com necessidade demonstrada, alternativa correta, medição e regressão. Eliminar Wasm fica em v2.0.0 e não elimina automaticamente a emulação dos binários convidados.

## Ordem, dependências e capacidade

O [índice de versões](VERSION_INDEX.md) contém todas as 69 issues: 1 mestre, 13 versões e 55 tarefas, sendo 43 novas e 12 reaproveitadas. Cada tarefa tem uma única versão responsável. As relações nativas de sub-issues foram conferidas pela API do GitHub; links de dependência não significam tarefa concluída.

Executar uma fatia funcional por vez. Prioridade imediata: #36 inventário/baseline; #37 gate de evidências; #38 infraestrutura de validação; concluir #1/#11/#20. Depois provar executor/boot/terminal antes de ampliar funcionalidades. Rede, gráficos e hardware dependem dessa fundação. O marco inicial v0.2.0 entrega boot e terminal; persistência e a qualificação funcional original #6 ficam em v0.3.0, pois #6 depende de #5. O produto completo exige v1.0.0.

Não há datas ou promessa de duração. Estimar cada tarefa após reproduzir sua base e provar a integração de maior risco. Atualizar a estimativa na issue com premissas, capacidade individual e bloqueios. Trabalho de pesquisa não recebe estimativa de implementação garantida. Dispositivos e orçamento indisponíveis bloqueiam a qualificação correspondente; não justificam aprovação fictícia.

## Critérios de produto completo

1. Cada linha obrigatória da [matriz](FEATURE_MATRIX.md) está implementada, ligada a PR e validada com evidências no commit candidato.
2. Todas as tarefas obrigatórias da v0.1.2 à v1.0.0 foram concluídas pelos critérios próprios, sem testes exigidos pulados ou falhas intermitentes aceitas.
3. Regressão integrada #68, qualificação física #69, distribuição/licenças/segurança #70 e gate final #71 passaram.
4. O mesmo APK assinado e validado foi publicado a partir de main protegida, com hash, versão, fonte correspondente, notas e recuperação documentados.

“100% testado e validado” significa 100% dos critérios aprovados para o perfil declarado. Não significa prova de ausência de bugs, cobertura universal de aparelhos ou cobertura de código de 100%. Recurso obrigatório impossível no Android continua bloqueado até decisão explícita do usuário sobre escopo; não pode ser excluído da contagem para anunciar paridade integral.

## Perfis e estratégia de testes

Perfil inicial: ARM64/arm64-v8a, Android 15, Moto G15. Memória disponível, versão exata do sistema, GPU/driver e capacidades precisam ser medidos e registrados, não presumidos a partir do nome do modelo. #69 define perfis adicionais, orçamento de memória/temperatura/bateria e critérios quantitativos antes dos testes. A compatibilidade com páginas de 16 KiB deve ser verificada no empacotamento e em ambiente adequado.

Testes unitários Rust e limites JNI protegem contratos; integração testa dispositivos/serviços; testes de ponta a ponta usam kernel e imagens reais; testes físicos comprovam interação, ciclo de vida e hardware. Simulação e hardware têm registros separados. Comparação com upstream usa a mesma imagem, carga e configuração documentadas. Casos negativos incluem negação/revogação de permissões, disco cheio, rede ausente, interrupção do processo, entrada inválida, incompatibilidade de snapshot e falta de memória.

Não executar modelos pagos ou serviços externos pagos. Clientes de IA do catálogo usam fixtures/mocks na automação e ficam identificados como não validados em serviço real. Não presumir acesso a hardware USB físico: #59 pode avançar com dispositivo virtual, mas validação física exigida continua bloqueada até disponibilidade/autorização.

## Processo de desenvolvimento e publicação

Fluxo: issue → critérios e plano de teste → branch feature/fix → PR para develop → verificações/revisão → integração autorizada → PR para main → APK candidato → evidências e aprovação do arquivo exato → publicação. Usar Conventional Commits e SemVer. PR de implementação referencia a tarefa; PRs parciais usam `Refs`, sem encerrar automaticamente trabalho incompleto. A issue de versão só fecha depois da publicação verificada.

Toda versão, inclusive correção patch, precisa de issue de versão própria e tarefas de regressão vinculadas. Uma versão existente não pode ser reutilizada para um binário diferente. Não criar todas as issues patch hipotéticas antecipadamente: abrir quando houver problema reproduzível e escopo definido. A [política de release](RELEASE_POLICY.md) e o [registro de candidato](CANDIDATE_TEMPLATE.md) especificam os campos necessários. #37 implementará bloqueio automático e testes de rejeição.

## Riscos e decisões pendentes

| Risco | Consequência | Tarefa e decisão |
|---|---|---|
| Executor sem troca de tarefas/memória compatível | Bloqueia boot e todo o restante | #2/#3: prova com Linux real; não substituir por Wasm trivial |
| Baseline diferente do módulo fixado | Promessas de features inexistentes no APK | #36: conciliar versões e fixar artefatos |
| Restrições Android/background/memória | Processo encerrado ou UI bloqueada | #40/#60/#62/#69: ciclo de vida, recursos e testes físicos |
| GPU, codecs, USB e BLE variam | Paridade indisponível em certos perfis | #52–#59/#69: medir capacidades, tratar falhas; bloquear obrigação não cumprida |
| Snapshots incompatíveis ou disco alterado | Corrupção/perda de estado | #43/#61: consistência, backups e rejeição segura |
| Redistribuição de kernel, imagens e codecs | Distribuição sem fontes/avisos adequados | #36/#70: inventário e obrigações por componente |
| Gate de evidência ainda ausente | CI verde não impede publicação prematura | #37 antes de próxima publicação |
| Portabilidade sem Wasm inviável | v2 não pode ser prometida | #7–#10: decisão explícita de viabilidade |

## Evoluções condicionais

v1.1.0 só anuncia melhorias depois de reproduzir limitações e medir resultados com regressão. v1.2.0 avalia protótipos de host WASI/FreeDOS que não compõem a imagem estável de referência. v2.0.0 investiga biblioteca nativa sem Wasm. Concluir uma investigação com resultado negativo é válido como pesquisa, mas não conta como feature implementada nem autoriza APK que a anuncie. Não fechar a issue mestre como produto completo se restarem obrigações aceitas; experimentos descartados precisam de decisão e motivo registrados.

## Fontes e manutenção

- [README fixado](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).
- Fontes específicas estão em cada tarefa e linha da matriz. Blob README: `fdaa65e836cf7e2f6f4159d6eb3da4577f510a83`.
- [Foreground services Android](https://developer.android.com/develop/background-work/services/fgs) e [USB host](https://developer.android.com/develop/connectivity/usb/host): consultar a documentação aplicável ao SDK usado antes de implementar; não presumir suporte universal.
- [Sub-issues GitHub](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues).

Ao descobrir requisito ausente, criar sub-issue, ampliar matriz e critérios da versão, analisar dependências e revalidar a aprovação afetada. Não marcar checklist por intenção, PR aberto ou resultado de mock. Estado atual vive no GitHub; os JSONs são um retrato do planejamento e não uma sincronização automática.
