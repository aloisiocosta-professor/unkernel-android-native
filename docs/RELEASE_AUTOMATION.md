# Candidato, evidência e publicação do mesmo APK

Implementação para #11/#20/#37/#38. Código proposto, sujeito a revisão e integração; não comprova operação de produção nem validação física. A v0.1.2 continua sendo diagnóstico Android/Rust, sem executor Wasm ou boot Linux.

| Etapa | Workflow | Resultado |
|---|---|---|
| Construir | Build APK candidate (`release.yml`) | APK assinado e atestado, hashes e metadados; nenhuma release |
| Registrar validação | Collect APK validation evidence | JSON consistente com todos os requisitos e o candidato exato |
| Conferir e aprovar | Publish validated APK: preflight + ambiente | Estado remoto, APK, atestado, evidências e comentário de aprovação exato |
| Publicar | Publish validated APK: publish | Mesmos bytes, fontes e evidências; conferência do download/tag antes de fechar a issue |

## Fonte de verdade e bloqueios atuais

`release/policy.json` fixa repositório, applicationId, contas aprovadoras, ambiente e checks. `certificate_sha256: null` é deliberado: o responsável ainda não forneceu o certificado público da chave permanente. O programa recusa essa configuração; não cria, troca nem solicita valores de chaves privadas. Configurar o fingerprint público por PR revisado e os secrets pelo canal privado do GitHub é trabalho de #11. A chave de debug não qualifica uma release.

`release/versions/0.1.2.json` associa a issue de versão #23, versionCode 3, seis tarefas obrigatórias, 28 critérios e os critérios de publicação da issue pai. Critérios novos do plano não podem ser removidos ou alterados sem revisão da matriz. As listas de aceite remotas também precisam coincidir com o manifesto. Versões futuras precisam de manifesto próprio; a ausência bloqueia o processo, inclusive para patches.

Main ainda precisa dos checks exigidos no arquivo de política, aplicáveis a administradores, e do fluxo de PR configurado em #20. O ambiente `android-release` precisa de revisão configurada e restrição de branch. O código não altera essas configurações. Mesmo que o ambiente esteja sem revisão, a ausência de registro de aprovação exato no endpoint de reviews reprova a publicação. Os gates não interpretam a existência do arquivo YAML como configuração administrativa aplicada.

## Construção

Executar explicitamente `Build APK candidate` em main, com versão igual a Cargo/Android e ao manifesto. As verificações CI, auditoria de dependências, CodeQL Android/Python, harness e revisão de dependências precedem assinatura. SDK/NDK são provisionados no runner; não há instalação no computador do usuário nem WSL.

A assinatura exige os secrets já definidos do ambiente. O candidato inclui `candidate.apk`, `candidate.json`, `build.json` e `SHA256SUMS`. O APK é atestado com o workflow construtor e preservado em artefato cujo nome inclui run/attempt. A construção não publica tag/release. Uma nova tentativa de build é outro candidato; a aprovação antiga não se aplica.

## Registro dos testes

O modelo [0.1.2.json](../release/templates/0.1.2.json) começa com todos os resultados `not_executed`, hashes e datas inválidos como placeholders. Ele é recusado até ser preenchido com observações reais. Usar o APK assinado baixado do candidato, nunca substituí-lo por debug/rebuild. Registrar cada critério, resultado, commit/hash, esperado/observado, data UTC e referência de evidência do próprio repositório. Nos testes físicos, registrar modelo, build Android, ABI e GPU; não incluir número de série, dados pessoais, senhas ou tokens. São três critérios físicos explícitos nessa versão; testes de outras versões não são presumidos.

Submeter o JSON como dado no workflow `Collect APK validation evidence`, junto à versão e run do candidato. O job aceita apenas uma conta aprovadora configurada e execução manual em main. Os inputs passam por variáveis de ambiente e JSON estrito, sem avaliação de código. O coletor baixa e verifica APK/assinatura/atestado e associa o registro ao ID e digest do artefato. Datas anteriores à criação do candidato, testes não passados, perfis incompletos e simulação como físico reprovam. O workflow não transforma declaração em prova física: a conta aprovadora continua responsável por revisar a evidência real.

## Aprovação e publicação

Executar `Publish validated APK` em main com versão, run do candidato e run do coletor. O preflight consulta a API autenticada do GitHub, sem executar conteúdo de issue/artefato. Exige:

- Main no mesmo commit, checks obrigatórios aplicáveis a todos e execução mais recente bem-sucedida pelo GitHub Actions.
- Issue da versão aberta, escopo nativo de sub-issues exato e filhas encerradas como completed, sem critérios pendentes. Alterar critérios remotos exige revisar o manifesto.
- Runs e artefatos do próprio repositório, main, evento/workflow esperados, commit e tentativa exatos; nenhum fork, artefato expirado ou coleção parcialmente paginada.
- ZIP e APK com hashes corretos; nenhuma entrada adicional, duplicata, symlink ou travessia de caminho; extração limitada e sem executar o conteúdo.
- Verificação com apksigner, zipalign e aapt, certificado pinado, identidade/versionCode/ABI e atestado pelo GitHub CLI com repositório, workflow, ref e commit esperados. Falha ou indisponibilidade não têm fallback permissivo.
- Todos os critérios do candidato e as datas coerentes. Dados fornecidos pelo usuário não substituem aprovação autenticada.

O resumo do preflight apresenta o comentário exato `approve-apk ...`, com versão, commit, hash do APK, hash das evidências, run e tentativa da publicação. A pessoa responsável deve revisar os arquivos e inserir esse comentário ao aprovar o ambiente. Uma aprovação genérica, de outra conta, de outro ambiente, de outra tentativa ou seguida de rejeição não passa. O código não solicita nem produz essa aprovação automaticamente.

Depois da aprovação, o publisher repete todo o preflight por conta própria. Um JSON local com `release_authorized: true` não concede autorização. O script não aceita um pacote fornecido pelo chamador: ele obtém artefatos e prova autenticada novamente, depois cria os arquivos de release sem compilar. Inclui APK idêntico, manifestos, evidências, licença, hashes e arquivo das fontes do commit. Não inclui keystore ou secrets. Novos componentes/kernel/imagens exigem inventário e cumprimento de licenças revisados antes de integração; o pacote atual só redistribui a base diagnóstica.

Após publicar, baixa o APK para comparar bytes e confere que a tag aponta ao commit. Somente então reconfere as issues, marca os itens rastreados da versão e a encerra como completed. Não substitui ativos ou tags existentes. Se a publicação ocorrer, mas a conferência/atualização da issue falhar, preserva a release e deixa a issue pendente para reconciliação; não tenta apagar ou substituir a versão.

## Limites e evidências de implementação

Artefatos intermediários ficam por até 90 dias, sujeitos à política do repositório. As evidências finais seguem nos ativos versionados da release. Se um artefato expirar antes de validação/publicação, construir novo candidato e repetir a validação. Atualizar main entre construção, coleta e publicação bloqueia o fluxo e exige candidato novo. As verificações remotas não são uma transação atômica com a criação da release; os bytes e a tag continuam fixados ao commit aprovado, e estado mutável é conferido novamente antes da publicação.

Testes locais usam GitHub, aprovação, certificado e APK sintéticos. Eles verificam rejeições e orquestração, não validam um telefone. O build Android de CI é diagnóstico debug. A operação completa de assinatura/coleta/aprovação/publicação ainda depende dos secrets, proteção configurada, revisão e testes físicos; #11/#20/#37/#38 permanecem abertas até evidência específica.

Fontes de integração: [histórico de reviews](https://docs.github.com/en/rest/actions/workflow-runs#get-the-review-history-for-a-workflow-run), [artefatos e digests](https://docs.github.com/en/rest/actions/artifacts), [verificação de atestados](https://cli.github.com/manual/gh_attestation_verify). O cliente só faz GET; downloads removem o token antes de seguir redirects para storage HTTPS permitido.
