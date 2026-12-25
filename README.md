# Unkernel Native Android — 0.1.1

Base de aplicativo Android com interface nativa, núcleo Rust e ponte JNI mínima
em C. Destino: `arm64-v8a`, incluindo o Moto G15. Sem WebView.

**Estado: APK ARM64 de diagnóstico compilado e verificado no CI do PR #19,
ainda sem teste em aparelho. Não inicializa Linux, não executa WebAssembly e
não contém terminal nem imagem Alpine.**

Repositório: https://github.com/aloisiocosta-professor/unkernel-android-native

Project: https://github.com/users/aloisiocosta-professor/projects/9

Consulte `docs/GITHUB.md` para CI/CD, segurança, proteção e assinatura.

## Escopo aprovado

A primeira versão funcional terá interface Android nativa, executor WebAssembly
e comunicação com o sistema por um hospedeiro Rust. O kernel continuará em
WebAssembly. Eliminar essa camada será uma evolução independente, registrada
nas issues futuras de `docs/issues/`.

A versão 0.1.1 deste pacote atualiza o planejamento; a implementação continua
sendo a base de diagnóstico descrita abaixo. O executor ainda não foi integrado.
Consulte `docs/ROADMAP.md` para a ordem e os critérios de entrega.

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

Saída do build local; um APK debug já foi produzido no GitHub Actions do PR #19:
`app/build/outputs/apk/debug/app-debug.apk`.

O APK de debug é assinado com chave de desenvolvimento. A entrega não inclui
chave de publicação. O processo de release deve usar uma chave própria protegida.
Os workflows CI, Security, Dependency review e CodeQL validam alterações.
O workflow Release APK reconstrói, assina e publica prereleases versionadas
exclusivamente a partir de main protegida, após os gates. Exige secrets de
assinatura configurados no ambiente android-release; sem eles falha sem publicar.

## Validação

- `cargo test --manifest-path native/Cargo.toml --locked`: cinco testes Rust.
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

## Melhoria contínua

`AGENTS.md` orienta correções por evidência e revisão humana.
`docs/LEARNING.md` registra as lições confirmadas. O workflow `Pipeline feedback`
prepara issues de falhas automaticamente depois de integrado à branch padrão;
não gera correções nem faz merge.
