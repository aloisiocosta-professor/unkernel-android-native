# Integração no desenvolvimento individual

A regra autorizada pelo proprietário dispensa aprovação de outra pessoa,
inclusive aprovação do último push. A proteção exige PR, resolução de conversas,
branch atualizada e checks aprovados. Force push, exclusão e bypass administrativo
continuam bloqueados. O workflow não cria reviews de aprovação.

## Estado verificado em 25/12/2026

Main e develop exigem os oito checks abaixo, aplicados também aos administradores,
PR, branch atualizada e resolução de conversas. Não exigem aprovação humana,
aprovação de Code Owners nem aprovação por pessoa diferente do último pusher.
Force push e exclusão estão bloqueados.

A fila #19 → #79 → #80 → #81 → #21 → #82 → #84 foi integrada, e #87 levou
o conjunto à main. O run [51798795123](https://github.com/aloisiocosta-professor/unkernel-android-native/actions/runs/51798795123)
integrou #88 como github-actions[bot] no commit
`183fac2401566ca70fbd802c01fb93457c14bd0a` e disparou a verificação posterior
[51798839909](https://github.com/aloisiocosta-professor/unkernel-android-native/actions/runs/51798839909).
A issue #83 registra os resultados operacionais e os limites da validação.

## Etapas da ativação inicial

1. Salvar main com zero aprovações e sem exigência de aprovação do último push,
   mantendo os quatro checks já disponíveis: CI Gate, Dependency audit,
   CodeQL analysis e Dependency review.
2. Integrar a fila existente na ordem #19, #79, #80, #81, #21, #82 e #84.
   Atualizar as bases e executar novamente os checks quando a base mudar.
3. Promover develop por um PR release para main após a validação.
4. Exigir também Harness and dependency graph, CodeQL Python release gate,
   CodeQL JavaScript automation e Solo integration regression tests em main e
   develop. Sem os oito checks na proteção, a automação recusa qualquer merge.

A edição preparada no formulário não significa que a proteção foi salva.
O workflow precisa chegar à branch padrão para executar por agenda e workflow_run.
Não habilitar aprovação artificial por bots para satisfazer a regra antiga.

## Critérios da automação

Somente PRs não rascunhos da conta aloisiocosta-professor, no próprio repositório,
com destino main ou develop são elegíveis. Main aceita fix/ e release/;
develop também aceita feature/, docs/ e chore/. Dependabot, forks e labels
blocked, do-not-merge ou manual-review ficam fora do merge automático.
PRs novos aguardam a integração dos seis PRs anteriores da fila inicial.

A automação verifica ancestralidade da base, proteção aplicada a todos, checks
mais recentes do GitHub Actions no SHA exato e estado do PR imediatamente antes
do merge. Mudanças em native/, scripts/probe/, probes/ ou engine-probe.yml
exigem também Pinned kernel inventory and JSPI reference.
Ela realiza um merge comum, sem bypass, limitado a um PR por execução.
Branches desatualizadas aguardam atualização; não são reescritas pela automação.

O código privilegiado vem do commit imutável do workflow na branch padrão.
Não há checkout do PR no job com permissão de merge. A verificação posterior
recebe somente main/develop e o SHA resultante e é disparada explicitamente,
pois merges com GITHUB_TOKEN não disparam automaticamente novos workflows push.

## Validação e publicação

Os testes cobrem origem e autor, ordem, checks ausentes ou falhos, reruns,
proveniência, mudança de SHA, base desatualizada, proteção, limites de branch,
rejeição do GitHub e despacho da verificação posterior.
A integração de código não autoriza publicação. Permanecem os critérios de
aceite por issue, teste físico quando exigido, assinatura e aprovação específica
da release. Um APK de diagnóstico não comprova inicialização do Linux.
