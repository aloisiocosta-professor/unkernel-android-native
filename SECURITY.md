# Relato de vulnerabilidades

Não publique credenciais, dados privados ou provas exploráveis em uma issue
pública. Utilize a opção de relato privado de vulnerabilidade do GitHub quando
ela estiver habilitada neste repositório.

O aplicativo está em protótipo. Somente a versão em desenvolvimento recebe
correções neste momento. Não há alegação de isolamento de código hostil.

## Controles do desenvolvimento

Pull requests, revisão humana, CI, auditoria de dependências, CodeQL para C e
Kotlin/Java, revisão de dependências e Actions fixadas por SHA. Clippy e testes
cobrem o núcleo Rust; CodeQL neste projeto não analisa Rust.

As chaves de assinatura pertencem aos secrets do ambiente `android-release` e
nunca ao repositório, artefatos ou logs. Releases do protótipo são prereleases.
Recursos que dependem de configuração do GitHub devem ser conferidos em
`docs/GITHUB.md`; arquivos de workflow, sozinhos, não comprovam sua ativação.
