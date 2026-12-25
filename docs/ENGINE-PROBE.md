# M1: inventário e prova de suspensão

## Resultado executado

Foi baixado o módulo oficial `unkernel-up.wasm` da release
`v0.3.0-261211-8c60aa6`, correspondente ao commit
`8c60aa603a3e57e385b2abc7217702faf9a6cf81`. Seu tamanho e SHA-256 foram
conferidos contra os metadados de release. Os dados estão em
`probes/upstream.json`. O binário não foi incluído no repositório nem no APK.

O Node v24.24.0, V8 13.6.233.17-node.66, Linux x64, compilou o módulo real.
O inventário classificou 84 imports:

| Categoria | Quantidade |
|---|---:|
| Memória importada | 1 |
| Imports suspensivos | 5 |
| WASI síncrono | 10 |
| Diagnóstico síncrono | 1 |
| Dispositivos síncronos | 64 |
| Host do JIT | 3 |

Classificação baseada nos arquivos `js/core/kernel.ts` e `js/core/wasi.ts` do
mesmo commit. Seus blobs foram registrados no manifesto de origem. Não houve
leitura integral do repositório. Dispositivo síncrono não significa dispositivo
já implementado ou que possa ser desativado por um retorno genérico de sucesso.

Os cinco imports suspensivos são `unkernel.wasm_switch_to`,
`unkernel.wasm_snapshot_point`, `wasi_snapshot_preview1.poll_oneoff`,
`wasi_snapshot_preview1.sched_yield` e `wasi_snapshot_preview1.proc_exit`.
Foram encontrados `_start`, `ret_from_fork`, `wasm_host_irqs` e `_end`.

Uma fixture independente executou duas chamadas suspensas na mesma instância
Wasm. Os locais foram preservados e os resultados foram 80 e 110. Também foram
exercitados retorno síncrono do import, retomada por temporizador e propagação
de rejeição. A rejeição não demonstra liberação de todos os recursos do kernel.
O relatório executado está em `probes/results/reference-v8.json`.

## Limites

O módulo real foi compilado, mas não instanciado nem inicializado. A fixture
não implementa a ABI real de `ret_from_fork`. Não houve executor incorporado ao
APK, compilação de V8 via Rust, verificação no Android ou medição de boot.
Node foi usado como referência de comportamento do V8; não é dependência do APK.
Os resultados não selecionam o executor final e não encerram a issue #2.

## Scanner Rust

`native/src/wasm_manifest.rs` inventaria imports de função e memória, incluindo
limites, memória compartilhada e memory64, sem alocar RAM do convidado.
Recusa entradas truncadas, limites de tamanho excedidos e tipos de import que
ainda não suporta. Não valida instruções, assinaturas de função, todos os tipos
ou a validade completa do módulo. A compilação pelo V8 é verificação separada.

O CLI `wasm-manifest` produz JSON para comparação com o inventário do V8.
As assinaturas ainda precisam de extração completa antes de implementar o host.

O workflow 51685960261 passou no commit
`cb5f127d2720e8b05a415f7e9ac486fcd8b3bba7`: testes Rust, Clippy, comparação
dos 84 imports e prova JSPI. O scanner encontrou memória importada de 32 bits,
não compartilhada, com mínimo de 175 páginas e máximo de 65.536 páginas Wasm.
Esses limites declarados não medem o consumo real nem a RAM necessária ao boot.
Relatórios disponíveis em
https://github.com/aloisiocosta-professor/unkernel-android-native/actions/runs/51685960261 .

## Reprodução

1. Baixar a URL fixada em `probes/upstream.json` e verificar tamanho e SHA-256.
2. Executar os testes Rust e Clippy com Rust 1.85.1.
3. Gerar inventário com `cargo run --manifest-path native/Cargo.toml --bin
   wasm-manifest --locked -- CAMINHO_DO_MODULO`.
4. Com Node 24.24.0, executar `node scripts/probe/inventory.cjs
   CAMINHO_DO_MODULO CAMINHO_DO_JSON_RUST`.

O workflow `Wasm engine probe` executa esses passos e guarda somente relatórios.
Os testes Node foram executados localmente. Rust e a comparação com o módulo
real foram executados no workflow acima. Novos commits exigem consultar suas
próprias execuções; o resultado não deve ser transferido automaticamente.

## Próximo experimento

Avaliar incorporação de V8 por uma biblioteca nativa controlada por Rust,
mantendo interface Android sem WebView. Essa alternativa pode preservar JSPI
por meio de um adaptador JavaScript interno; não implica reescrever o kernel.
Ainda precisa provar build Android ARM64, interface do host, memória, ciclo de
vida e a troca de tarefas do kernel real. A decisão permanece aberta.

O README atual de rusty_v8 documenta cross-compilation para
`aarch64-linux-android` com `V8_FROM_SOURCE=1`. O trecho correspondente de
`build.rs` também trata Android. Foram consultados o README (blob
`f641abd592d346a0d970809355fffd038cc992be`) e esse arquivo (blob
`d777ae27330dfe9c471c9f7bfac74a3f388be42f`), não o repositório integral.
Isso é evidência de um caminho de build documentado, não de um build realizado
neste projeto. Fixar uma versão do binding antes do experimento de incorporação.

Wasmtime também permanece candidato a investigar. Sua API assíncrona, por si
só, não demonstra que as tarefas do kernel possam manter chamadas concorrentes
na mesma instância. Não foi testado neste experimento e não foi descartado.

Fontes primárias consultadas:

- https://github.com/pithings/unkernel/tree/8c60aa603a3e57e385b2abc7217702faf9a6cf81
- https://v8.dev/blog/jspi-newapi
- https://v8.dev/docs/embed
- https://github.com/denoland/rusty_v8
- https://docs.wasmtime.dev/api/wasmtime/struct.Store.html
