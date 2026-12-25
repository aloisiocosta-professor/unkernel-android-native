# GitHub: desenvolvimento e distribuição

Repositório público: https://github.com/aloisiocosta-professor/unkernel-android-native

Project: https://github.com/users/aloisiocosta-professor/projects/9

## Fluxo individual autorizado

Alterações entram por PR. Develop integra desenvolvimento; main recebe mudanças
validadas por branches fix/ ou release/. O proprietário autorizou integração
automática após checks, sem aprovação humana obrigatória e sem aprovação do
último push por outra pessoa. Não criar reviews artificiais para cumprir a regra.

Em 25/12/2026, main e develop foram verificadas com PR obrigatório, branch
atualizada, conversas resolvidas, oito checks do GitHub Actions e aplicação das
regras também a administradores. Force push e exclusão estão bloqueados.
Nenhuma dessas exigências é desativada pelo workflow de merge.

Checks obrigatórios nas duas branches:

- CI Gate
- Dependency audit
- CodeQL analysis
- Dependency review
- Harness and dependency graph
- CodeQL Python release gate
- CodeQL JavaScript automation
- Solo integration regression tests

O workflow Solo PR integration considera somente PRs elegíveis do proprietário,
confere origem, ancestralidade, proteção, SHA e os checks mais recentes. Não
integra Dependabot ou forks automaticamente. Mudanças de núcleo/probe também
exigem a prova de inventário/JSPI. Consulte [SOLO_AUTOMATION.md](SOLO_AUTOMATION.md).

## Pipelines implementados

| Workflow | Finalidade |
|---|---|
| CI | Rust, Clippy, JNI, APK ARM64 debug, assinatura/ZIP, actionlint e regressões |
| Security | Auditoria RustSec de dependências e configuração |
| Dependency review | Bloquear novas dependências com vulnerabilidades altas/críticas em PR |
| CodeQL | Analisar C e Kotlin/Java com build manual; não cobre Rust |
| Engineering harness | Executar loop limitado e validar grafo/evidências |
| Release gate CodeQL | Analisar o gate Python |
| Automation CodeQL | Analisar a automação JavaScript |
| Solo integration tests | Verificar regressões do merge e despacho posterior |
| Solo PR integration | Fazer merge comum de um PR elegível por execução |
| Post-merge verification | Validar o SHA integrado e executar pipelines reutilizáveis |
| Build APK candidate | Construir, assinar e atestar um candidato imutável |
| Collect APK validation evidence | Associar resultados ao candidato exato |
| Publish validated APK | Publicar os mesmos bytes após preflight e aprovação específica |
| Dependabot | Propor atualizações semanais de Actions, Cargo e Gradle |
| Pipeline feedback | Registrar metadados de falha em issue por workflow/branch |

Actions externas usam SHA completo. Tokens têm permissões por job; PRs não
recebem chave de assinatura. O merge usa código do commit do workflow na branch
padrão, sem executar código do PR no job privilegiado. A verificação posterior
é disparada explicitamente: merges com GITHUB_TOKEN não geram novos workflows
push automaticamente. Auditorias não comprovam ausência de vulnerabilidades.

## Evidências operacionais

A fila #19 → #79 → #80 → #81 → #21 → #82 → #84 foi integrada. O PR #87
promoveu o conjunto para main após nove workflows aprovados no commit
e0257b13554e571e56d3286163af21ee5b4b59cb, incluindo correção da concorrência
do harness reutilizável.

O run [51798795123](https://github.com/aloisiocosta-professor/unkernel-android-native/actions/runs/51798795123)
integrou #88 como github-actions[bot], sem review de aprovação ou bypass.
Merge: 183fac2401566ca70fbd802c01fb93457c14bd0a. A verificação posterior
[51798839909](https://github.com/aloisiocosta-professor/unkernel-android-native/actions/runs/51798839909)
foi disparada no SHA exato. A issue #83 registra o resultado final dessa execução.
As respostas GET /branches/main e /branches/develop confirmaram os oito checks
com enforcement_level=everyone; as opções de PR/revisão e bloqueios também
foram conferidas na interface após salvar.

## Releases

Construção, validação e publicação são etapas separadas. Consulte
[RELEASE_AUTOMATION.md](RELEASE_AUTOMATION.md), release/policy.json e o contrato
versionado de requisitos. A integração de código não autoriza publicação.

Build APK candidate é manual em main. O candidato assinado e atestado tem seus
bytes preservados; evidências precisam se referir ao mesmo APK. Publish validated
APK revalida origem, issues, checks, assinatura, evidências e aprovação específica.
Não substituir uma release existente nem reconstruir o APK após o aceite.

O certificado público continua não configurado na política, e o gate falha
fechado. Não houve teste físico, boot Linux ou publicação de release nesta etapa.
Configuração do ambiente android-release e assinatura continuam pendentes na
issue #20. Nenhuma chave ou credencial nova foi criada.

Secrets necessários no ambiente de release:

| Secret | Conteúdo |
|---|---|
| ANDROID_KEYSTORE_B64 | Keystore de release codificado em Base64 |
| ANDROID_KEYSTORE_PASSWORD | Senha do keystore |
| ANDROID_KEY_ALIAS | Alias da chave existente |
| ANDROID_KEY_PASSWORD | Senha da chave |

Manter backup privado da chave e usá-la nas atualizações futuras. Não colar secrets
em issues, PRs, arquivos, logs ou mensagens públicas. Restringir o ambiente a main.
Sem configuração e aceite completos, a publicação permanece bloqueada.
O APK debug disponível é diagnóstico e usa chave de desenvolvimento.

## Projects

A configuração registrada do Project inclui onze workflows disponíveis e
sincronização de status. Auto-add filtra is:issue,pr deste repositório;
auto-archive filtra is:closed updated:<@today-30d. Sub-issues entram automaticamente.
As automações nativas acompanham itens, PRs e revisões. Auto-close fecha issues
movidas a Done; só mover a Done após cumprir os critérios de aceite.

O Project é privado. Não há credencial de Projects nos workflows. CI, logs,
artefatos e releases permanecem nas páginas do repositório e são referenciados
pelas issues; Projects não substitui o histórico de execução do Actions.

## Verificação de configuração

Conferir a persistência de cada regra após salvar; autenticação de identidade
não comprova o salvamento de outras alterações. Não recarregar ou renovar a
sessão contra instrução vigente do proprietário. Registrar bloqueios concretos.

A proteção individual das duas branches foi concluída. A configuração completa
de release, verificação das demais opções de segurança e critérios físicos
seguem rastreados nas issues #20/#23. Este documento não os declara concluídos.
