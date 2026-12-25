# Diferença entre baseline e módulo de referência

Auditoria parcial em 25/12/2026, Refs #2/#36/#43/#61. Evidência legível por máquina: [upstream-source-audit.json](planning/upstream-source-audit.json).

A baseline do plano é `0dbb368c2a11c609a415c4dba2f379e6925e1df6`. O módulo usado pela prova M1 vem de `8c60aa603a3e57e385b2abc7217702faf9a6cf81`, com SHA-256 `00c447f7a6ff672b773d002b7e917982f436cf188a5a858f680d78798e084b69`. Esses commits não podem ser tratados como a mesma versão funcional.

| Fonte selecionada | Resultado da comparação de blobs |
|---|---|
| `js/core/kernel.ts` | Diferente: baseline `00b6763e…`, referência `02f6394a…` |
| `js/core/wasi.ts` | Idêntico: `fb177367…` nos dois commits |

Foram recuperados integralmente esses dois arquivos em cada commit e comparadas suas identidades e linhas. A interpretação abaixo se restringe às diferenças selecionadas; não houve leitura integral do repositório nem auditoria completa de licenças/imagens.

Na fonte da baseline, o hospedeiro passou a tratar relatos de início/fim de sync do kernel e acompanhamento de flush persistente. Também há captura/restauração de overlays CowDisk para snapshots independentes, validações adicionais de restauração e sinal de cancelamento no boot. A reserva de memória do boot passou a considerar o cache de código convidado. São mudanças já existentes no upstream, não melhorias implementadas neste aplicativo.

Isso afeta os critérios de persistência, consistência de snapshots, cancelamento e orçamento de memória. O próprio código distingue kernels que reportam sync dos mais antigos; não é válido atribuir ao módulo antigo as garantias da nova fonte apenas porque ele compila.

O [PR #82](https://github.com/aloisiocosta-professor/unkernel-android-native/pull/82) conferiu 83 imports de função e uma memória importada do módulo fixado contra o V8. [A execução](https://github.com/aloisiocosta-professor/unkernel-android-native/actions/runs/51759457437) passou Rust/Clippy e testes de incompatibilidade de tipos. Ela não instanciou o kernel nem alocou memória convidada. Essa evidência pertence ao módulo de referência antigo, não comprova equivalência com a baseline nova e não seleciona runtime Android.

Antes de anunciar paridade, #36 precisa reconciliar SDK, kernel, dispositivos e imagens: obter/construir um artefato correspondente à baseline e repetir inventário/tipos/tarefas/regressões, ou propor uma mudança explícita do escopo de baseline. Este trabalho não troca silenciosamente o módulo fixado. #43/#61 devem validar sync, flush e snapshots no conjunto efetivamente distribuído. Licenças e fontes de todos os componentes continuam pendentes.
