# Escopo e ordem de implementação

Decisão registrada em 24/12/2026. A numeração 0.1.1 identifica o pacote de
desenvolvimento, não uma primeira versão funcional aprovada em aparelho.

## Primeira versão funcional: Android nativo com WebAssembly

Entregar interface Android, hospedeiro Rust, executor WebAssembly incorporado e
adaptação da comunicação com o sistema. Executar o Linux real e oferecer console
interativo e persistência do disco convidado. Alvo inicial: Android ARM64.

| ID local | Trabalho | Depende de | Situação |
|---|---|---|---|
| V1-01 | Compilar e validar base Android/Rust | — | Base escrita; APK pendente |
| V1-02 | Fixar upstream e validar executor Wasm | — | Pendente; risco técnico principal |
| V1-03 | Implementar serviços do hospedeiro e iniciar kernel | V1-01, V1-02 | Pendente |
| V1-04 | Conectar console Android ao shell real | V1-03 | Pendente |
| V1-05 | Integrar disco convidado persistente | V1-03 | Pendente |
| V1-06 | Validar ciclo de vida e entrega ARM64 | V1-04, V1-05 | Pendente |

As issues foram publicadas no repositório
https://github.com/aloisiocosta-professor/unkernel-android-native/issues .
V1-01 a V1-06 correspondem a #1 a #6; V2-01 a V2-04, a #7 a #10.
Project vinculado: https://github.com/users/aloisiocosta-professor/projects/9 .

O executor só será escolhido após prova de compatibilidade com a troca de
tarefas. Não trocar esse requisito por uma demonstração de Wasm genérico.

## Critério para chamar a primeira versão de funcional

APK compilado e instalado em aparelho ARM64; kernel inicializado por executor
embutido; shell executando comandos reais; arquivo convidado preservado após
desligamento normal e nova inicialização; interface responsiva; tratamento
visível de falhas de inicialização e falta de memória. Registrar resultados,
ambiente e limitações. O contador do protótipo não satisfaz esses critérios.

Rede convidada, interface gráfica Linux, áudio, câmera, USB, múltiplas CPUs e
otimizações ficam para incrementos posteriores ao console e ao disco. Caso
incluídos, cada recurso precisará de implementação e validação próprias.

## Evolução futura: eliminar completamente o WebAssembly

| ID local | Trabalho | Condição |
|---|---|---|
| V2-01 | Investigar kernel adaptado como biblioteca nativa Android | Ramo experimental independente |
| V2-02 | Portar memória, tarefas e serviços para execução nativa | Viabilidade demonstrada em V2-01 |
| V2-03 | Integrar kernel e kwemu nativos ao aplicativo | V2-02 e contrato do hospedeiro definido |
| V2-04 | Comparar versões e decidir migração | Protótipo nativo funcional e referência V1 |

A versão futura precisará de portabilidade real do kernel adaptado e do seu
ambiente de execução. Não se resume a recompilar o `.wasm` com o NDK. Rust e o
código C/Zig existente são as opções iniciais; Assembly AArch64 fica restrito a
necessidades comprovadas. Eliminar Wasm não significa eliminar automaticamente
a emulação dos programas ARM64, e não concede privilégios de kernel ao APK.

Não há promessa de viabilidade, prazo ou ganho de desempenho para a evolução.
Ela pode ser descartada se exigir uma reescrita desproporcional ou perder as
propriedades necessárias ao funcionamento correto do Linux.
