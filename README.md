# Unkernel Native Android — 0.1.2

Base de aplicativo Android com interface nativa, núcleo Rust e ponte JNI mínima
em C. Destino: `arm64-v8a`, incluindo o Moto G15. Sem WebView.

**Estado: base de diagnóstico integrada à main pelo PR #87, com APK ARM64
compilado e verificado no CI. Ainda sem validação física, boot Linux,
executor WebAssembly no APK, terminal ou imagem Alpine.**

Repositório: https://github.com/aloisiocosta-professor/unkernel-android-native

Project: https://github.com/users/aloisiocosta-professor/projects/9

Consulte `docs/GITHUB.md` para CI/CD, segurança, proteção e assinatura.

## Escopo aprovado

A primeira versão funcional terá interface Android nativa, executor WebAssembly
e comunicação com o sistema por um hospedeiro Rust. O kernel continuará em
WebAssembly. Eliminar essa camada será uma evolução independente, registrada
nas issues futuras de `docs/issues/`.

A versão 0.1.2 prepara o pipeline de candidato/evidências/publicação; o aplicativo
continua sendo a base de diagnóstico descrita abaixo. O executor ainda não foi integrado.
Consulte `docs/ROADMAP.md` para a ordem e os critérios de entrega.

## Planejamento completo e versões

O [plano mestre](docs/planning/MASTER_PLAN.md) organiza 13 versões e 55 tarefas.
O [índice completo](docs/planning/VERSION_INDEX.md) liga todas as issues e sub-issues;
a [matriz de funcionalidades](docs/planning/FEATURE_MATRIX.md) relaciona capacidades
do original, responsáveis e validação. A [política de release](docs/planning/RELEASE_POLICY.md)
exige issue por versão e publicação do mesmo APK assinado que foi validado.
O gate de #37 foi implementado e integrado pelo PR #87; operação de produção,
assinatura e validação física continuam pendentes. Criar o plano não implementa as funcionalidades. A paridade obrigatória está prevista para v1.0.0, com melhorias
e a variante sem Wasm em etapas condicionais posteriores.

Estado observado em 25/12/2026: #19, #79, #80, #81, #21, #82 e #84 foram
integrados em ordem, e o PR #87 promoveu o conjunto para main. Os nove workflows
passaram no commit `e0257b13554e571e56d3286163af21ee5b4b59cb`.
[CI e APK de diagnóstico](https://github.com/aloisiocosta-professor/unkernel-android-native/actions/runs/51797079250).
A integração da prova parcial não equivale a runtime no APK nem boot Linux.

## O que o código faz

O botão de diagnóstico chama Rust por JNI, grava um contador no diretório
privado do aplicativo, sincroniza a gravação e lê o estado na chamada seguinte.
O contador é um diagnóstico do hospedeiro, não um sistema de arquivos Linux.
Um estado inválido gera erro sem substituir o arquivo existente. A interface
executa o acesso ao disco em uma thread de trabalho.

Não exige root. Não solicita permissões de rede, câmera, microfone ou arquivos
compartilhados. Os dados pertencem ao app e são removidos na desinstalação.

## Compilação proposta

Ambiente de referência: Linux x86-64 ou runner GitHub Actions. Não usa WSL.
Pré-requisitos já instalados:

- JDK 17 ou 21, Gradle 8.11.1.
- Rust 1.85.1 com alvo `aarch64-linux-android`.
- SDK Android Platform 35, Build Tools compatíveis com AGP 8.9.2.
- Android NDK 28.0.13004108 e CMake 3.22.1 do SDK.
- Variável `ANDROID_HOME` apontando para o SDK.

Execute `bash scripts/build-android.sh`. O script verifica requisitos; não
instala componentes. Gradle/Cargo podem resolver componentes de build e
dependências pela rede; o núcleo Rust não tem dependências externas.

Saída de compilação debug (sem qualificação de release):
`app/build/outputs/apk/debug/app-debug.apk`.

O APK de debug é assinado com chave de desenvolvimento. A entrega não inclui
chave de publicação. O processo de release deve usar uma chave própria protegida.
Os workflows CI, Security, Dependency review e CodeQL validam alterações.
O pipeline separa construção do candidato, coleta de evidências e publicação
dos mesmos bytes após aprovação explícita. Consulte [a automação de release](docs/RELEASE_AUTOMATION.md).
O certificado público ainda não está configurado; o gate falha fechado. Não houve
publicação nem qualificação física. A configuração de produção permanece pendente.

## Validação

- `cargo test --manifest-path native/Cargo.toml --locked`: testes do núcleo e do inventário Wasm.
- `cargo clippy --manifest-path native/Cargo.toml --all-targets --locked -- -D warnings`.
- `bash scripts/check-bridge.sh`: teste do limite JNI com ambiente JNI simulado.
- `bash scripts/build-android.sh`: compilação cruzada + APK.
- No aparelho: executar diagnóstico duas vezes; fechar o processo, reabrir e
  executar novamente. O contador deve continuar. Essa verificação não foi feita.
- Conferir as bibliotecas `libunkernel_core.so` e `libunkernel_jni.so` no APK,
  alinhamento ELF/ZIP para páginas de 16 KiB e funcionamento no Android 15.

Consulte `docs/VALIDATION.md` para o que realmente foi executado e
`docs/SPEC.md` para as próximas etapas de integração do Linux.

## Licenciamento

Os arquivos originais desta base usam MIT, conforme `LICENSE`.
Nenhum código, kernel ou imagem do unkernel foi redistribuído neste pacote.
Ao integrar o projeto original, conservar avisos e cumprir as licenças de cada
componente. Não presumir que o kernel Linux é MIT.

Projeto independente, sem afiliação declarada aos autores do unkernel.

## Automação de engenharia

O [harness, loop e grafo](docs/ENGINEERING_HARNESS.md) executa verificações limitadas,
registra evidências e rejeita dependências inválidas/falhas intermitentes. Consulte
o documento para os comandos e limites. Este primeiro perfil valida a infraestrutura;
não comprova boot Linux, teste físico nem autorização de release.


O [fluxo individual](docs/SOLO_AUTOMATION.md) dispensa revisão humana obrigatória
para merge, preservando PR e checks. Main e develop exigem os oito checks, branch atualizada e resolução de conversas,
com bloqueio de force push, exclusão e bypass. O PR #88 foi integrado pelo
workflow como github-actions[bot], com despacho da verificação posterior no SHA
exato do merge. O bot recusa PRs que não atendam à política.
A aprovação específica de publicação de APK continua separada.

## Preparação do executor

A [prova M1](docs/ENGINE-PROBE.md) fixa o módulo e exercita inventário/JSPI de referência. Não incorpora runtime ao APK nem comprova boot Linux. A reconciliação com a baseline e a execução Android permanecem pendentes.
