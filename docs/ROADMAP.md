# Roadmap de entrega Android

Plano atualizado em 24/12/2026: [issue mestre #22](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/22).

O [plano completo](planning/MASTER_PLAN.md), o [índice de todas as issues](planning/VERSION_INDEX.md), a [matriz de funcionalidades e validação](planning/FEATURE_MATRIX.md) e a [política por versão](planning/RELEASE_POLICY.md) substituem a lista inicial resumida. As issues #1–#11 e #20 foram reaproveitadas. A hierarquia contém 13 versões e 55 tarefas; todas permanecem planejadas, sem aceite presumido.

| Versão | Entrega | Issue |
|---|---|---|
| v0.1.2 | Fundação, assinatura, rastreabilidade e gate de evidência | #23 |
| v0.2.0 | Executor Android e primeiro Linux interativo | #24 |
| v0.3.0 | Distros, discos e persistência | #25 |
| v0.4.0 | Rede, tailnet e comunicação host–guest | #26 |
| v0.5.0 | Desktop, janelas, entrada e acessibilidade | #27 |
| v0.6.0 | GPU, vídeo, áudio e câmera | #28 |
| v0.7.0 | Serial, BLE e USB | #29 |
| v0.8.0 | SMP, múltiplas VMs, snapshots e memória | #30 |
| v0.9.0 | SDK, CLI, catálogo e compatibilidade Linux | #31 |
| v1.0.0 | Paridade integral da baseline e qualificação física | #32 |
| v1.1.0 | Melhorias de limitações reproduzidas, condicionais | #33 |
| v1.2.0 | Protótipos experimentais, condicionais | #34 |
| v2.0.0 | Variante sem WebAssembly, condicionada à viabilidade | #35 |

As primeiras dez versões compõem o escopo obrigatório de paridade. Cada uma precisa de sua issue de versão, tarefas concluídas por critérios e evidências, regressão e validação física quando exigida. Publicar exatamente o APK assinado validado, sem reconstruir após aprovação; fechar a issue somente após conferir a publicação. O gate automático completo ainda deve ser implementado em #37. Não houve alteração de workflow ou proteção de branch por este planejamento.

O APK diagnóstico não inicializa Linux. O marco v0.2.0 exige kernel real e shell interativo; persistência ampla chega em v0.3.0. Não selecionar executor sem provar as necessidades de memória e troca de tarefas. v1.0.0 exige toda a matriz obrigatória; indisponibilidade de hardware ou impossibilidade de recurso não contam como teste aprovado. A variante sem Wasm exige portabilidade real do kernel/ambiente, não conversão direta de `.wasm` para assembly.
