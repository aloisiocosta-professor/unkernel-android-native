# GitHub: desenvolvimento e distribuição

Repositório público: https://github.com/aloisiocosta-professor/unkernel-android-native

Project: https://github.com/users/aloisiocosta-professor/projects/9

## Fluxo de trabalho

Branches `feature/*`, `fix/*` e `chore/*` entregam alterações por pull request.
`develop` integra desenvolvimento; `main` recebe somente mudanças revisadas e
validadas. Não habilitar auto-merge sem autorização do responsável. Requerer
revisão humana e verificações em main; sem colaborador adicional, o próprio
autor não consegue aprovar seu PR. Nesse caso, manter o PR aberto para revisão.

## Pipelines implementados

| Workflow | Finalidade |
|---|---|
| CI | Testes Rust, Clippy, testes JNI, APK ARM64 debug, verificação de assinatura/ZIP e actionlint |
| Security | Auditoria RustSec de dependências e verificação das configurações |
| Dependency review | Bloquear novas dependências com vulnerabilidades altas/críticas em PR |
| CodeQL | Analisar C e Kotlin/Java com build manual; não cobre Rust |
| Release APK | Reexecutar CI, Security e CodeQL; assinar APK; atestar origem; publicar prerelease |
| Dependabot | Propor atualizações semanais de Actions, Cargo e Gradle |
| Pipeline feedback | Abrir ou atualizar issue com metadados de execução que falhou; ativação após merge em main |

Actions externas são fixadas por SHA completo. Dependabot atualiza por PR;
nenhuma atualização recebe aprovação automática. Tokens usam permissões mínimas
por job. PRs não recebem chave de assinatura. A auditoria não comprova ausência
de vulnerabilidades. Arquivos de workflow não comprovam execução bem-sucedida;
consultar o histórico de Actions e registrar eventuais bloqueios.

## Releases

Disparar `Release APK` manualmente na branch main, informando a versão SemVer
sem `v`. O workflow confere a versão no Cargo e no Android, a branch protegida,
os quatro checks obrigatórios aplicados a todos e o commit de origem. Repete a
verificação antes de publicar e recusa substituir release existente. Uma main
marcada como protegida, mas sem os checks exigidos, não habilita a publicação.

O nome do APK é `unkernel-native-VERSAO-arm64-v8a.apk`. A release inclui
`SHA256SUMS`, metadados de build e atestado de origem. Enquanto o aplicativo for
protótipo, releases são marcadas como prereleases. Não confundir assinatura do
APK com assinatura do commit ou atestado de build: são controles diferentes.

Não foi gerada chave de assinatura nesta tarefa. Configurar no ambiente
`android-release`:

| Secret | Conteúdo |
|---|---|
| ANDROID_KEYSTORE_B64 | Keystore de release codificado em Base64 |
| ANDROID_KEYSTORE_PASSWORD | Senha do keystore |
| ANDROID_KEY_ALIAS | Alias da chave existente |
| ANDROID_KEY_PASSWORD | Senha da chave |

Manter backup privado da chave. Usar a mesma chave para atualizações futuras.
Não colar secrets em issues, PRs, arquivos, logs ou mensagens públicas. Restringir
o ambiente a main. Sem os secrets, a assinatura falha e a publicação não ocorre.

## Projects

Configurados na interface: onze workflows disponíveis e sincronização de status.
Auto-add filtra `is:issue,pr` exclusivamente deste repositório. Auto-archive
filtra `is:closed updated:<@today-30d`. Sub-issues entram automaticamente;
itens adicionados, fechados, reabertos, PR vinculado, PR mesclado, revisão aprovada
e alterações solicitadas atualizam o fluxo. Auto-close fecha issues movidas a
Done; só mover a Done após cumprir os critérios de aceite.

O Project permanece privado, sem necessidade de credencial de Projects no
workflow: as automações nativas fazem a sincronização. CI, logs, artefatos e
releases ficam nas respectivas páginas do repositório e são referenciados pelas
issues; Projects não substitui o histórico de execução do Actions.

## Verificação de configuração

Após a implantação, conferir proteção efetiva de main e develop, checks
obrigatórios, automações e execução real dos pipelines. Não registrar uma opção
como aplicada até confirmar sua persistência no GitHub. Autenticação adicional
do GitHub pode impedir salvar configurações administrativas; registrar o bloqueio
sem enfraquecer a proteção.

Estado confirmado pela API após a confirmação administrativa: main está
protegida, porém a lista de checks obrigatórios ainda está vazia. É necessário
adicionar CI Gate, Dependency audit, CodeQL analysis e Dependency review depois
de registradas as execuções. A proteção de develop e o ambiente de release
ainda precisam ser configurados e verificados. A confirmação administrativa
não substitui essa verificação de cada opção.


## Pipeline v0.1.2 em desenvolvimento
A proposta do PR #81 substitui publicação na construção por candidato, coleta de evidências e publicação dos mesmos bytes com aprovação exata. Consulte [RELEASE_AUTOMATION.md](RELEASE_AUTOMATION.md). Certificado, configuração administrativa, revisão e validação física continuam pendentes. Relatos anteriores deste documento são históricos e não qualificam a nova versão.
