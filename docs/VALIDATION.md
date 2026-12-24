# Validação executada em 24/12/2026

| Verificação | Resultado |
|---|---|
| Sintaxe Bash dos dois scripts | Passou |
| Leitura de Cargo.toml e Cargo.lock com tomllib | Passou |
| Leitura XML do manifesto | Passou |
| Resolução do caminho CMake até o núcleo Rust | Passou |
| Compilação C com `-Wall -Wextra -Werror` | Passou |
| Ponte JNI: seis casos com stub Rust | Passou com AddressSanitizer e UndefinedBehaviorSanitizer |
| Testes Rust | Passaram no GitHub Actions; cinco testes reais |
| Clippy | Passou no GitHub Actions |
| Gradle, compilação cruzada e APK | Primeira execução bloqueada por sdkmanager ausente no runner; correção proposta |
| Teste em Android/Moto G15 | Não executado |
| Inicialização do kernel Linux | Não implementada |
| Workflow GitHub Actions | Publicado e executado; CI/CodeQL falharam no setup Android e Security no parser RustSec antigo |

A máquina tem runtime Java, mas não possui cabeçalhos JNI do JDK. Para verificar
somente a ponte C, foram usados cabeçalhos oficiais do OpenJDK em diretório
temporário externo ao pacote. Não foi instalado JDK nem toolchain.

- `jni.h`: blob `8240e05d774906c640b661bc7fe13b26eb1cfd0e` de
  https://github.com/openjdk/jdk/blob/master/src/java.base/share/native/include/jni.h
- `jni_md.h`: blob `b4ed87e0c48b5951d8e005f202efa934daed4beb` de
  https://github.com/openjdk/jdk/blob/master/src/java.base/unix/native/include/jni_md.h

O LeakSanitizer falhou por incompatibilidade com ptrace neste ambiente. O teste
foi repetido com `ASAN_OPTIONS=detect_leaks=0` e passou. Isso não comprova ausência
de vazamentos. AddressSanitizer e UndefinedBehaviorSanitizer permaneceram ativos.

Os seis casos cobrem array nulo, caminho vazio, caminho excessivo, NUL embutido,
exceção JNI pendente e encaminhamento de caminho válido/retorno do Rust. O stub
retorna 42; esse teste não executa o núcleo Rust nem o Android.

O script Android interrompeu corretamente com `Ferramenta ausente: cargo`.
Nenhum APK foi produzido. A base deve ser compilada e testada antes de ser
apresentada como aplicativo funcional.

## Primeira execução remota

Commit: `158cb971f2454b6939a1019dcbe0310064e0d7c2`.

CI: https://github.com/aloisiocosta-professor/unkernel-android-native/actions/runs/51650014588

Os testes Rust, Clippy, actionlint e verificação de configuração passaram.
O setup Android falhou com `sdkmanager: command not found`. A auditoria com
cargo-audit 0.21.2 falhou ao interpretar o formato atual da base RustSec.
Foi preparada uma correção com setup-android explícito e cargo-audit 0.23.0
usando Rust 1.88.0 para a ferramenta. O núcleo continua em Rust 1.85.1.
Não tratar essa correção como validada antes de uma nova execução bem-sucedida.
