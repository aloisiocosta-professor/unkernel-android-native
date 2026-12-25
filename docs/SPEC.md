# Especificação de integração nativa

Data: 24/12/2026. Proposta; inicialização Linux ainda não executada.

## Objetivo

Executar um ambiente Linux do unkernel dentro de um APK ARM64 com interface
Android e hospedeiro Rust, sem WebView. Preservar inicialmente o kernel
WebAssembly e o emulador kwemu em Zig. A linguagem do hospedeiro não elimina a
emulação dos programas convidados.

## Escopo definido pelo usuário

A versão inicial funcional inclui interface Android, executor WebAssembly e
adaptação da comunicação com o sistema. Preservar WebAssembly é uma decisão
dessa versão. A eliminação completa de WebAssembly pertence a uma versão
futura, com investigação e critérios próprios; não bloqueia a primeira entrega.

O pacote 0.1.1 registra essa separação. A base atual ainda não incorpora um
executor. Os marcos abaixo são trabalho planejado, salvo indicação explícita.

## Evidência consultada

Foi consultado o README e o arquivo `js/core/kernel.ts` do projeto
https://github.com/pithings/unkernel . Não foi feita leitura integral do repositório.
O conector retornou o blob `00b6763eac52c0243b11efaac6eed5d30ca12820` para
`kernel.ts`. O link `main` é móvel: antes da implementação do hospedeiro completo,
fixar um commit completo e o módulo Wasm correspondente.

O arquivo usa `WebAssembly.Suspending` para `wasm_switch_to` e
`wasm_snapshot_point`, além de `WebAssembly.promising` em `_start` e
`ret_from_fork`. Também descreve imports suspensivos de WASI, memória de 64 bits
ou variante reduzida para 32 bits, dispositivos e múltiplas CPUs opcionais.

## Decisões

1. Kotlin mínimo para ciclo de vida, interface e integração Android.
2. Rust para o hospedeiro. C somente na ponte JNI; não reescrever kwemu.
3. Primeiro alvo ARM64, uma CPU convidada e console textual.
4. Sem escolher um executor Wasm antes de demonstrar suspensão, retomada,
   reentrada e múltiplas pilhas conforme o protocolo do kernel.
5. Sem habilitar JIT do kwemu, rede, GPU e dispositivos opcionais no primeiro
   experimento. Desativação efetiva depende do módulo upstream selecionado.
6. Nenhuma promessa de desempenho ou consumo de memória antes de medir.

## Marcos e critérios de aceite

| Marco | Entrega | Evidência exigida | Estado |
|---|---|---|---|
| M0 | Android → JNI → Rust e arquivo privado | APK compilado, contador continua após encerrar processo | Código entregue; validação Android pendente |
| M1 | Compatibilidade do executor | Módulo upstream fixado; imports classificados; suspensão/retomada e `ret_from_fork` demonstrados | Parcial: módulo fixado, inventário e JSPI de referência; ABI real e Android pendentes |
| M2 | Linux mínimo | `_start`, console real e `/init` com código de saída registrado | Pendente |
| M3 | Shell Alpine | Executar `uname`, `echo` e processos filhos reais | Pendente |
| M4 | Disco convidado | Arquivo criado no Linux sobrevive ao encerramento normal e reinício | Pendente |
| M5 | Rede e ciclo de vida | DNS/HTTPS, pausa/retomada, desligamento e tratamento de falta de memória | Pendente |

O diagnóstico de M0 não comprova M1–M5. Compilar uma biblioteca Android não
comprova compatibilidade com o kernel. Uma função assíncrona do executor não
comprova, sozinha, equivalência às pilhas e reentradas de JSPI.

O experimento executado e seus limites estão em `docs/ENGINE-PROBE.md`.

## Experimento decisivo de M1

Fixar um módulo do upstream e listar imports/exports por ferramenta de análise
Wasm. Classificar cada import como síncrono, suspensivo ou dispositivo opcional.
Reproduzir um ciclo de duas tarefas: A suspende, B inicia em pilha própria, B
suspende e A retoma preservando a pilha e o valor de retorno. Exercitar término
de tarefa, temporizador, ociosidade e cancelamento. Testar o modelo de memória
do módulo selecionado. Não substituir suspensão por retorno fictício ou loop
bloqueante na thread da interface.

Se nenhum executor avaliado suportar o comportamento necessário, registrar
incompatibilidade e estimar adaptação do runtime/arch-wasm. Não trocar
silenciosamente por WebView nem afirmar que a integração está concluída.

## Arquitetura futura

Interface Android e serviço de execução → ponte JNI → hospedeiro Rust → executor
Wasm → kernel unkernel e kwemu → programas Linux ARM64.

O hospedeiro precisa fornecer relógios, aleatoriedade, entrada/saída de console,
initrd, linha de comando, troca de tarefas e memória. Depois, dispositivo de
bloco e rede. Manter os imports e seus tipos alinhados ao módulo fixado.

## Verificação no Moto G15

Registrar versão do Android, RAM disponível, tamanho da memória convidada,
tempo até o prompt, pico de memória e falhas. Primeiro testar RAM convidada
modesta, ajustada à imagem; valores ainda a confirmar. Não copiar o padrão de
2 GiB do hospedeiro web sem medir no aparelho. Interromper de forma controlada
ao exceder o orçamento. Diferenciar encerramento normal de processo morto pelo
Android. Não prometer sobrevivência a perda abrupta sem testes de disco.

## Pendências de distribuição

Auditar licenças do kernel, kwemu, executor e imagem de distribuição antes de
empacotar. Validar exigências Android aplicáveis à versão publicada, assinatura,
alinhamento de páginas e política de execução em segundo plano. A presente base
não implementa serviço persistente, terminal ANSI ou execução em segundo plano.
