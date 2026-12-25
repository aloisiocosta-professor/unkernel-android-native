# Política de APK por issue de versão

Contrato de 24/12/2026. Em 25/12 foi proposta [implementação automática](../RELEASE_AUTOMATION.md) em #37, separando candidato, evidências e publicação. Integração, configuração do certificado/ambiente e validação física continuam pendentes. A existência deste documento não aplica proteções administrativas.

## Estados e evidências

`Backlog → implementação → revisão → pronto para candidato → validando → aprovado para publicar → publicado → concluído`.

O estado do Project é apoio visual. Nunca é a única evidência. Reprovação, mudança de commit ou de bytes do APK retorna o candidato a validando; alteração de requisito reabre as tarefas afetadas.

## Condições para publicar

1. Existe issue de versão única, com versão SemVer, escopo, todas as tarefas obrigatórias e critérios explícitos. Hotfix também exige issue, regressão e nova versão patch.
2. As tarefas obrigatórias estão concluídas como `completed`, com implementação e evidência própria. Fechamento como duplicate/not_planned não comprova requisito. Investigação não substitui implementação.
3. PRs chegaram a main protegida pelo fluxo autorizado. Fixar commit completo; confirmar branch, configuração de checks exigidos e resultados aplicáveis a esse commit, sem contornar proteção. Branch avançada após a seleção exige política explícita e nova checagem do candidato.
4. Compilar e assinar o candidato uma vez. Guardar APK, SHA-256, certificado público da assinatura, versionName/versionCode, ABI, kernel/imagens e proveniência. Não expor keystore, senhas ou dados privados.
5. Executar todos os testes exigidos e regressões anteriores. Associar resultados ao commit e, para testes de instalação, ciclo de vida e hardware, ao hash do APK assinado. Teste pulado, não executado ou flaky obrigatório reprova. Resultados de debug não qualificam automaticamente o APK release.
6. Registrar validação física por perfil quando exigida, com ambiente, passos, esperado/observado e evidência sanitizada. Mock não conta como hardware; não disponível não conta como passou. Exceções só mudam o escopo mediante decisão explícita e não sustentam anúncio de paridade integral.
7. Aprovação humana explícita referencia versão, commit e hash exatos, com identidade e registro verificáveis. Uma marcação de checkbox, comentário de agente ou “CI verde” não equivale a essa aprovação. Qualquer mudança/rebuild invalida a aprovação.
8. Job de publicação recebe o artefato imutável validado, verifica hash/assinatura e reavalia os gates. Não recompila. Publica exatamente esse APK em tag única apontando ao commit de main, acompanhado por relatórios, notas de limitações, inventário/licenças, fontes exigidas e instruções de recuperação.
9. Confirmar os arquivos publicados, seu hash e tag. Só então fechar a issue de versão. Falha de publicação mantém a issue aberta e permite repetir apenas a publicação do mesmo candidato, sem substituir ativos já publicados.

v0.x é prerelease experimental. A primeira release estável v1.0.0 exige #68–#71 e toda a matriz obrigatória. Melhorias e variantes condicionais têm sua própria qualificação. A identificação SemVer planejada não obriga publicar uma versão inviável.

As tarefas #11 e #71 validam e preparam o candidato. A publicação efetiva pertence à issue de versão (#23/#32), encerrada depois da conferência. A obrigação de publicar não é um requisito de fechamento de uma tarefa que precisa estar fechada antes da publicação. Essa separação preserva todos os testes e evita dependência circular.

## Gate a implementar em #37

Manifesto legível por máquina com schema versionado e validação estrita: issue da versão, filhos obrigatórios, critérios/IDs de teste, links das execuções/PRs, perfil, commit, versão, APK e hash, assinatura pública e aprovação. Verificar identidade/autorização da aprovação por mecanismo estabelecido do GitHub; não confiar em JSON editável ou texto de issue como autorização isolada. Permissões mínimas, ações fixadas e segredos só no contexto de release. Nunca executar código/artefato vindo de comentário ou PR não confiável no job privilegiado.

Testes negativos obrigatórios do gate: issue ausente/errada; tarefa aberta ou encerrada sem completar; evidência faltante; teste pulado/falho/flaky; mock como físico; commit divergente; APK/hash/assinatura divergentes; aprovação ausente ou anterior à alteração; versão/tag já publicada; origem fora de main; proteção/check obrigatório ausente; licença/fonte obrigatória ausente. Falha fecha o caminho de publicação, sem fallback permissivo.

O workflow original compilava/assinava/publicava após verificações técnicas, sem gate integral de issue, evidência física e aprovação do hash. A proposta de #37 separa construção e publicação e valida essas condições; sua operação real ainda exige evidências e configuração. Retenção de artefato deve durar toda a validação; artefato expirado exige novo candidato e nova aprovação. Nenhuma evidência deve inventar resultado ou converter falta de acesso em sucesso.

## Regressão e manutenção

Uma nova release inclui requisitos cumulativos das anteriores. Mudança de kernel, imagem, executor, SDK/NDK ou migração de disco exige análise de impacto e regressão afetada. Manter backup e recuperação antes de migrações; downgrade só se demonstrado compatível. Incidentes reabrem tarefa/regressão e geram nova issue patch; nunca substituir silenciosamente o APK de uma tag existente.
