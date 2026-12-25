# Matriz de funcionalidades e validação

Baseline: `pithings/unkernel@0dbb368c2a11c609a415c4dba2f379e6925e1df6`. Inventário documental inicial; auditoria de código e reconciliação do módulo são critérios de #36. Estado inicial de todas as linhas: **planejado, sem aceite de paridade**. A existência de código/prova parcial não marca requisito concluído.

Cada grupo abaixo corresponde a uma tarefa real, tem versão, dependências, fonte e critérios de validação. O destino é a adaptação Android/Rust descrita na issue; componentes de navegador exigem comportamento nativo equivalente. Critérios quantitativos ainda indefinidos devem ser fixados antes do teste, nunca inventados após a medição.

[Índice de versões](VERSION_INDEX.md) · [Plano mestre](MASTER_PLAN.md) · [Política de release](RELEASE_POLICY.md)

## Fundação reaproveitada

| Issue | Destino e responsabilidade |
|---|---|
| [#1](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/1) | Base Android/Rust/JNI e compilação ARM64 |
| [#11](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/11) | Assinatura permanente e primeira prerelease validada |
| [#20](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/20) | Checks de main/develop e ambiente de release; configuração pendente |
| [#2](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/2) | Executor incorporado compatível com o kernel real |
| [#3](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/3) | Imports e serviços do hospedeiro; boot Linux |
| [#4](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/4) | Terminal/PTY conectado a shell real |
| [#6](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/6) | Ciclo de vida e qualificação funcional com persistência (v0.3.0; depende de #4/#5) |
| [#5](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/5) | Persistência real do disco convidado |
| [#7](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/7), [#8](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/8), [#9](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/9), [#10](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/10) | Variante sem Wasm: viabilidade, portabilidade, integração e comparação |

## GOV-01 — Congelar baseline e matriz completa de paridade

Issue [#36](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/36) · versão v0.1.2 · risco high · dependências: nenhuma interna. Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Commit e licenças do upstream | Planejado |
| Diferenças entre módulo 8c60aa6 e baseline 0dbb368 | Planejado |
| Catálogo e classificação released/experimental | Planejado |
| Perfis Android e equivalentes de APIs web | Planejado |

Validação exigida:

- Cada recurso tem issue, teste, destino Android e estado inicial
- Nenhum recurso sem vínculo na matriz
- Diferenças de versão avaliadas antes de trocar kernel ou SDK

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## GOV-02 — Bloquear releases sem issue de versão e evidências aprovadas

Issue [#37](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/37) · versão v0.1.2 · risco high · dependências: [#36](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/36). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Issue raiz por versão | Planejado |
| Contrato de validação | Planejado |
| SemVer e versionCode | Planejado |
| APK assinado, proveniência e hashes | Planejado |
| Revalidação antes da publicação | Planejado |

Validação exigida:

- Release sem issue falha
- Issue filha aberta, não validada ou sem teste físico obrigatório bloqueia
- Evidência de outro commit/APK é recusada
- Versão repetida e troca de chave não autorizada são recusadas
- Release válida referencia todas as issues e só fecha a raiz após publicar

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## GOV-03 — Implementar infraestrutura de testes e registro de validação física

Issue [#38](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/38) · versão v0.1.2 · risco high · dependências: [#36](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/36). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Testes unitários, integração e E2E | Planejado |
| Matriz de API/ABI/GPU | Planejado |
| Fixtures autorizadas | Planejado |
| Logs sem secrets | Planejado |
| Testes de regressão e falhas injetadas | Planejado |

Validação exigida:

- Runner e aparelho de referência registram commit, versão, ambiente e resultados
- Skip, flaky e teste não executado impedem aprovação do requisito
- Relatórios e arquivos necessários são preservados além da expiração dos artefatos temporários

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## CORE-01 — Validar ABI Linux e processos no kernel real

Issue [#39](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/39) · versão v0.2.0 · risco high · dependências: [#3](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/3). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| fork/exec/wait | Planejado |
| mmap e copy-on-write | Planejado |
| Threads e sinais | Planejado |
| /proc, epoll, namespaces e cgroups | Planejado |
| userfaultfd, fanotify e TUN convidados | Planejado |

Validação exigida:

- Processos pai/filho preservam resultados e códigos de saída
- Memória privada e compartilhada têm o comportamento esperado
- Sinais, epoll e limites de recursos funcionam sob carga
- Reutilizar testes upstream compatíveis e documentar os não executados

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## CORE-02 — Implementar controle Android de boot e ciclo de vida

Issue [#40](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/40) · versão v0.2.0 · risco high · dependências: [#3](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/3). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Cancelar boot | Planejado |
| Parada imediata versus poweroff | Planejado |
| Erros BootError/trap/panic e códigos de saída | Planejado |
| Thread separada da UI | Planejado |
| Rotação, foreground e processo morto | Planejado |

Validação exigida:

- Rotação e recriação não duplicam kernel
- Cancelamento interrompe downloads, compilação e boot sem recursos órfãos
- Poweroff sincroniza; stop informa risco de dados não persistidos
- Revogação de permissão, suspensão e encerramento do Android não corrompem estado confirmado

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## FS-01 — Gerenciar imagens Alpine, Debian, base BusyBox e distros próprias

Issue [#41](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/41) · versão v0.3.0 · risco high · dependências: [#5](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/5). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Download com tamanho/hash | Planejado |
| Cache, progresso e retomada | Planejado |
| Base sem distribuição | Planejado |
| Alpine e Debian | Planejado |
| Imagem erofs/ext4 personalizada | Planejado |
| Overlay separado por distribuição | Planejado |

Validação exigida:

- Boot offline após download validado
- Imagem truncada ou alterada é recusada
- apt/apk funcionam e estados de distros não se misturam
- Cancelar download não deixa imagem válida falsa
- Contrato kwroot/init e identidade da distro são verificados

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## FS-02 — Portar discos locais/HTTP, até 16 discos e arquivos do host

Issue [#42](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/42) · versão v0.3.0 · risco high · dependências: [#41](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/41). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| ext4/overlayfs/tmpfs/loop/FUSE | Planejado |
| Discos HTTP Range e copy-on-write | Planejado |
| Limite de 16 discos | Planejado |
| 9p, MemoryFs e arquivos calculados | Planejado |
| SAF Android e montagens somente leitura | Planejado |

Validação exigida:

- Leitura/escrita, renomear, seek e erros coincidem com o contrato
- 17º disco é recusado
- HTTP sem Range e disco cheio geram erros explícitos
- Guest não escapa da árvore autorizada nem escreve em montagem read-only
- Alteração host–guest respeita cache documentado

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## FS-03 — Entregar backup, restauração, modo seguro e migrações de disco

Issue [#43](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/43) · versão v0.3.0 · risco high · dependências: [#42](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/42). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Exportar/importar dados | Planejado |
| Criar e migrar formato de disco | Planejado |
| Reset com confirmação | Planejado |
| Modo seguro e recuperação | Planejado |
| Sync e erros EIO | Planejado |

Validação exigida:

- Backup restaurado preserva conteúdo e permissões convidados
- Falha/cancelamento/armazenamento cheio preserva último estado confirmado
- Atualização do APK preserva dados e chave
- Importação/exportação grande usa memória limitada e verifica integridade

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## NET-01 — Portar rede direta e Wisp com políticas explícitas

Issue [#44](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/44) · versão v0.4.0 · risco high · dependências: [#41](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/41). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| TCP, DHCP e DNS | Planejado |
| Backend direto e Wisp configurável | Planejado |
| UDP onde backend permite | Planejado |
| hostLoopback | Planejado |
| Rede desligada | Planejado |
| fetchRoutes e policyBackend | Planejado |

Validação exigida:

- TCP, DNS válido/inválido, TLS de bibliotecas estabelecidas e timeout são exercitados
- Política de destino não é burlada por redirecionamento de endereço
- Modo sem rede não abre conexões
- Wisp indisponível não provoca fallback oculto
- Registrar half-close e limitações próprias do backend

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## NET-02 — Integrar Tailscale/Headscale e exit nodes no convidado

Issue [#45](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/45) · versão v0.4.0 · risco high · dependências: [#44](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/44). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Login interativo e auth key | Planejado |
| Identidade persistente | Planejado |
| MagicDNS e endereço 100.x | Planejado |
| DERP, subnet routes e exit node | Planejado |
| Configuração por UI e API | Planejado |

Validação exigida:

- Dois peers autorizados trocam dados e alcançam servidor convidado
- Exit node indisponível bloqueia tráfego sem vazá-lo ao backend
- Identidade não aparece em logs/backups abertos
- Reconexão e remoção de identidade são testadas
- Não substituir VPN/Tailscale/NextDNS do aparelho silenciosamente

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## IPC-01 — Portar vsock, connect/fetch e encaminhamento de portas

Issue [#46](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/46) · versão v0.4.0 · risco high · dependências: [#3](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/3). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| AF_VSOCK listen/connect | Planejado |
| Fluxos com backpressure e half-close | Planejado |
| HTTP/1.1 no convidado | Planejado |
| Forward limitado a loopback por padrão | Planejado |
| Erros e encerramento | Planejado |

Validação exigida:

- Servidor convidado responde sem rede externa
- Transferência binária e EOF preservam bytes
- Recusa, timeout, cancelamento e múltiplos clientes são verificados
- Nenhuma porta é exposta à LAN sem configuração explícita

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## IPC-02 — Portar memória compartilhada e comandos do host

Issue [#47](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/47) · versão v0.4.0 · risco high · dependências: [#46](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/46). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| kwshm, memfd e openId | Planejado |
| Views zero-copy e validade de vida | Planejado |
| Comandos host com args/env/cwd/stdio/signal | Planejado |
| Registrar/remover comandos | Planejado |

Validação exigida:

- Memória não é acessada após retomada, realocação ou parada invalidar view
- Backpressure e stdin binário não perdem bytes
- Kill cancela comando e não deixa callback órfão
- API não concede execução arbitrária no Android por padrão

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## UI-01 — Implementar framebuffer, evdev e controles Android

Issue [#48](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/48) · versão v0.5.0 · risco high · dependências: [#4](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/4). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| RGBA/framebuffer | Planejado |
| Esperar frame novo | Planejado |
| Teclado, mouse, roda, tablet e toque | Planejado |
| IME, clipboard e atalhos | Planejado |
| Redimensionamento e hotplug | Planejado |

Validação exigida:

- Frames e coordenadas correspondem à resolução/rotação
- Toque e teclado externo produzem eventos corretos
- Separar console e evdev conforme dispositivo aberto
- Foco, teclas presas e clipboard não vazam entre sessões

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## UI-02 — Portar janelas Wayland/X11 e compositor para superfícies nativas

Issue [#49](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/49) · versão v0.5.0 · risco high · dependências: [#48](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/48), [#47](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/47). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| wland e compositor | Planejado |
| Janelas independentes, foco e resize | Planejado |
| X11 e Wayland | Planejado |
| Apresentação de pixels sem WebView | Planejado |
| Integração futura GL/Vulkan | Planejado |

Validação exigida:

- Duas aplicações abrem e recebem foco independentemente
- Redimensionamento, fechar e reabrir não deixam superfícies órfãs
- Cliente X11 e Wayland são exercitados
- Limites de cópia/latência são medidos e documentados

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## UI-03 — Entregar desktop, múltiplos terminais e preferências completas

Issue [#50](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/50) · versão v0.5.0 · risco medium · dependências: [#49](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/49). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Launcher, dock e troca de janelas | Planejado |
| Até nove abas de terminal, sessões separadas e atalhos equivalentes | Planejado |
| Memória/CPU/rede/JIT/disco/GL/initrd/cmdline configuráveis | Planejado |
| Tema, wallpaper, export/reset e diagnósticos | Planejado |

Validação exigida:

- Cada opção equivalente aos parâmetros web/CLI produz o comportamento documentado
- Configuração inválida é recusada antes de boot
- Abas mantêm PTYs independentes e restauram foco
- Wallpaper local permite uso offline e evita tráfego inesperado

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## UI-04 — Validar acessibilidade, adaptação de tela e UX de falhas

Issue [#51](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/51) · versão v0.5.0 · risco medium · dependências: [#50](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/50). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| TalkBack, escala de fontes e contraste | Planejado |
| Retrato/paisagem e teclado virtual | Planejado |
| Permissões em contexto | Planejado |
| Mensagens de limite e recuperação | Planejado |

Validação exigida:

- Fluxos principais funcionam com leitor de tela
- Teclado não encobre ações essenciais
- Negação/revogação de permissão tem caminho de recuperação
- Validar no Moto G15 e no perfil de referência definido

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## GFX-01 — Portar virgl/GL/GLES e virtio-gpu para Android

Issue [#52](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/52) · versão v0.6.0 · risco high · dependências: [#49](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/49). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| GL 2.1 e GLES 3.0 da baseline | Planejado |
| Mesa virpipe e virtio_gpu | Planejado |
| Render node, KMS e hotplug | Planejado |
| Carregamento tardio/eager e estado do renderer | Planejado |

Validação exigida:

- eglinfo e amostras KMS/X11/headless têm resultado esperado
- Identificar GPU real versus software e medir frames
- Fallback sem GL é explícito
- Contexto perdido e resize não corrompem o convidado

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## GFX-02 — Portar Vulkan convidado e tradução/apresentação de shaders

Issue [#53](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/53) · versão v0.6.0 · risco high · dependências: [#52](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/52). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| ICD kwvk e capacidades da baseline | Planejado |
| SPIR-V e tradução do host | Planejado |
| Wayland, X11 e headless | Planejado |
| Carga sob demanda e diagnóstico | Planejado |

Validação exigida:

- vulkaninfo, vkcube/vkmark e app de referência executam no perfil suportado
- Capacidades anunciadas correspondem às disponíveis
- Shader inválido, perda de dispositivo e falta de suporte têm erro/fallback controlado

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## MEDIA-01 — Portar VA-API de vídeo e codecs do host

Issue [#54](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/54) · versão v0.6.0 · risco high · dependências: [#53](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/53). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Decode VP9/H.264/AV1/HEVC conforme capacidade | Planejado |
| Encode VP9 quando disponível | Planejado |
| NV12 e caminho dmabuf/GPU | Planejado |
| Perfis e aceleração declarados | Planejado |

Validação exigida:

- Usar arquivos de teste autorizados e verificar frames, timestamps e seek
- vainfo lista apenas perfis comprovados
- Testar software/hardware, erro de stream e perda de superfície
- Não confundir equivalência funcional com cópia literal de WebCodecs

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## MEDIA-02 — Portar reprodução ALSA e captura de microfone

Issue [#55](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/55) · versão v0.6.0 · risco high · dependências: [#48](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/48). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| ALSA e /dev/dsp | Planejado |
| PCM, formatos, volume/mute e buffering | Planejado |
| Captura mono e estado de permissão | Planejado |
| Liberar dispositivos ao parar | Planejado |

Validação exigida:

- Fixtures de áudio autorizadas preservam formato, canais e continuidade
- Mute e buffer não reproduzem conteúdo inesperado
- Microfone só é solicitado ao uso e encerra na revogação/parada
- Testar interrupções, latência e reconexão sem gerar música de teste

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## MEDIA-03 — Portar câmera V4L2 e codificação disponível

Issue [#56](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/56) · versão v0.6.0 · risco high · dependências: [#54](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/54). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| I420/NV12/YUYV | Planejado |
| Até 1280x720/30 fps conforme perfil | Planejado |
| H.264 quando disponível | Planejado |
| Padrão visual/quadros pretos e captura real | Planejado |

Validação exigida:

- v4l2-ctl e cliente de referência recebem formato e timestamps corretos
- Permissão somente ao streaming e liberação ao encerrar
- Trocar câmera, negar permissão e revogar durante uso são exercitados
- Desempenho é medido no aparelho, não presumido

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## DEV-01 — Portar serial com controle de sinais e interface nativa

Issue [#57](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/57) · versão v0.7.0 · risco high · dependências: [#46](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/46), [#50](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/50). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Até quatro portas ttyACM | Planejado |
| Baud, DTR/RTS/break e ordem das escritas | Planejado |
| Backend loopback e backend autorizado Android | Planejado |
| Conectar/desconectar pela UI | Planejado |

Validação exigida:

- Loopback valida bytes e sinais sem hardware
- Desconexão provoca hangup correto
- esptool/arduino-cli/MicroPython têm teste quando houver hardware autorizado
- Teste físico pendente não é substituído pelo loopback

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## DEV-02 — Portar Bluetooth LE/BlueZ e controle HCI compatível

Issue [#58](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/58) · versão v0.7.0 · risco high · dependências: [#57](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/57). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| VirtualLeController e proxy GATT | Planejado |
| BlueZ, bluetoothctl e clientes GATT | Planejado |
| Pairing pelo Android | Planejado |
| H4 quando transporte existir | Planejado |
| Backend falso e UI de dispositivos | Planejado |

Validação exigida:

- Central simulada cobre scan/connect/read/write/notify e erros
- Permissões, reconexão e troca de controlador são testadas
- Validar dispositivo BLE real autorizado no perfil físico
- Limites de BR/EDR, advertising e L2CAP não são anunciados como suporte inexistente

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## DEV-03 — Portar USB convidado e adicionar controles de conexão

Issue [#59](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/59) · versão v0.7.0 · risco high · dependências: [#58](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/58). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Root hub e URBs control/bulk/interrupt/isochronous da baseline | Planejado |
| Enumeração/configuração pelo Linux | Planejado |
| Filtros de interface e UsbManager | Planejado |
| FakeUsbBackend, unplug e UI ausente no upstream | Planejado |

Validação exigida:

- Simulação cobre enumeração, transferências, cancelamento e desconexão
- Provar cada tipo de transferência nas APIs Android sem root antes de declarar suporte
- HID/storage/áudio/vídeo restritos não são expostos silenciosamente
- Sem USB físico autorizado, qualificação física fica bloqueada, não aprovada

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## VM-01 — Portar worker, SMP e múltiplas máquinas isoladas

Issue [#60](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/60) · versão v0.8.0 · risco high · dependências: [#39](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/39), [#47](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/47). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Thread de kernel separada | Planejado |
| UP/SMP e CPU solicitada/efetiva | Planejado |
| Limite upstream até 16 CPUs com orçamento móvel | Planejado |
| Múltiplos kernels e transportes por memória/mensagens | Planejado |

Validação exigida:

- Boot com 1 e múltiplas CPUs, fallback e motivo são verificados
- Máquinas não compartilham estado indevidamente
- Carga concorrente não bloqueia UI nem termina outra VM
- Medir custo por CPU e respeitar capacidade do aparelho

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## VM-02 — Implementar snapshots consistentes, fork de discos e sessões destacáveis

Issue [#61](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/61) · versão v0.8.0 · risco high · dependências: [#60](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/60), [#43](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/43). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| snapshot/stop/commit/hold | Planejado |
| encode/decode e páginas livres | Planejado |
| Fingerprint, geração de disco, CPU/dispositivos | Planejado |
| CowDisk fork e bases imutáveis | Planejado |
| attach PTY, clocks e resets de conexão | Planejado |

Validação exigida:

- Falha/timeout de gravação mantém VM original executando
- Snapshot incompatível é recusado com causa
- Duas restaurações escrevem overlays independentes
- PTY destacável sobrevive; conexões não preserváveis são resetadas
- 9p/URBs/pacotes em voo e GPU ativa respeitam bloqueios documentados

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## VM-03 — Portar opções de memória, swap e cache de código

Issue [#62](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/62) · versão v0.8.0 · risco high · dependências: [#60](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/60), [#42](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/42). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Auto-memory e fallback | Planejado |
| zram/zswap mutuamente exclusivos | Planejado |
| ASLR configurável | Planejado |
| Code cache por CPU | Planejado |
| Tmpfs e falta de memória | Planejado |

Validação exigida:

- zswap exige disco e zram não é combinado sem contrato explícito
- Opções inválidas são recusadas
- OOM e pressão do Android preservam estado confirmado e mensagens úteis
- Medir RSS/PSS e custo de cache, sem copiar números do desktop

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## VM-04 — Validar kwemu/JIT, estatísticas e profiler

Issue [#63](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/63) · versão v0.8.0 · risco high · dependências: [#60](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/60). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Interpretador e JIT ARM64 | Planejado |
| Fallbacks FP/AdvSIMD/atômicos e recursos SIMD | Planejado |
| Estatísticas de memória/disco/rede/dispositivos/JIT | Planejado |
| Amostragem por instrução/tempo onde disponível | Planejado |

Validação exigida:

- Resultados do JIT coincidem com interpretador nos testes de conformidade upstream
- Não reconstruir ou alterar algoritmos criptográficos; verificar apenas correção funcional de bibliotecas existentes
- Profiler identifica gargalos com versões e condições registradas
- Amostra indisponível é indicada explicitamente

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## API-01 — Entregar SDK Rust/JNI e contratos equivalentes ao SDK original

Issue [#64](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/64) · versão v0.9.0 · risco high · dependências: [#61](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/61), [#47](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/47). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| createKernel, suporte e progresso | Planejado |
| exec/spawn/attach e PTY/pipes | Planejado |
| cwd/env/usuário/erros estruturados | Planejado |
| Mounts, comandos, console router e eventos | Planejado |
| Versão pública de API e exemplos | Planejado |

Validação exigida:

- Testes de contrato cobrem stdin/stdout/stderr binários, códigos, sinais e backpressure
- ENOSYS/ENOENT/EACCES/EREMOTE e timeout não viram sucesso
- Exemplos Android usam a biblioteca sem WebView
- Equivalência do SDK web/Node é documentada; não prometer npm dentro do APK sem port específico

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## API-02 — Entregar automação e equivalentes CLI para Android

Issue [#65](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/65) · versão v0.9.0 · risco medium · dependências: [#64](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/64). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Entrada programada e timeout | Planejado |
| Códigos 0/1/2/124/253/254/255 | Planejado |
| Boot customizado, mount/forward e restore | Planejado |
| Integração de testes e comandos autenticados | Planejado |

Validação exigida:

- Script reproduzível executa comando, espera e poweroff
- Timeout/cancelamento retorna resultado correto
- Entradas externas não autorizam comandos privilegiados do host
- Todas as opções CLI têm equivalente documentado ou pendência explícita de paridade

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## APPS-01 — Portar catálogo, instalação sob demanda e runtimes convidados

Issue [#66](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/66) · versão v0.9.0 · risco high · dependências: [#64](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/64), [#56](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/56). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Launcher e instalação de pacotes | Planejado |
| Node/npm/Python/Bun/uv e shims | Planejado |
| Overrides de versões e funcionamento offline | Planejado |
| Ferramentas de IA opcionais sem custos automáticos | Planejado |
| Wayland/X11, navegador e aplicações de referência | Planejado |

Validação exigida:

- Primeira execução, repetição e offline produzem resultados esperados
- Instalação incompleta é recuperável
- Só executar clientes de serviços pagos com autorização, usando mocks para contratos
- Validar matriz de apps fixada em GOV-01, incluindo representação de software/renderers

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## ABI-01 — Validar binários de outras arquiteturas e sistema Linux avançado

Issue [#67](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/67) · versão v0.9.0 · risco high · dependências: [#66](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/66), [#39](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/39). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| box64 e qemu-user/binfmt | Planejado |
| x86-64/i386 e demais stand-ins encontrados | Planejado |
| Debian/Alpine e distro própria | Planejado |
| systemd/Ubuntu e recursos de kernel usados pelos apps | Planejado |

Validação exigida:

- Executar fixtures autorizadas por arquitetura e comparar resultado esperado
- Não declarar compatibilidade de toda aplicação por passar hello world
- Testar inicialização, falha, código de saída e custo de emulação aninhada
- Matriz de aplicativos/arquiteturas suportados é explícita

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## QUAL-01 — Executar regressão completa de paridade e migrações

Issue [#68](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/68) · versão v1.0.0 · risco high · dependências: [#67](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/67), [#59](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/59), [#63](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/63). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Todas as features obrigatórias da baseline | Planejado |
| Integração entre módulos | Planejado |
| Atualizar/downgrade suportado e recuperação | Planejado |
| Matriz de requisitos e evidências | Planejado |

Validação exigida:

- 100% dos critérios obrigatórios e testes vinculados passam, sem skip pendente
- Nenhum defeito bloqueador/crítico conhecido fica aberto
- Versões antigas atualizam sem perda de dados no contrato declarado
- Lista de diferenças para upstream tem decisão explícita, sem marcar bloqueio como conclusão

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## QUAL-02 — Qualificar no Moto G15 e perfis Android/ABI/GPU aprovados

Issue [#69](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/69) · versão v1.0.0 · risco high · dependências: [#68](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/68). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Aparelho físico de referência | Planejado |
| Matriz de APIs planejadas e ABI ARM64 | Planejado |
| Pressão de RAM, bateria/temperatura e armazenamento | Planejado |
| Sessões prolongadas, rede instável e permissões | Planejado |

Validação exigida:

- Registrar modelo, Android, GPU, commit, APK/hash e procedimentos por perfil
- Aprovar limites de latência/memória/estabilidade antes da campanha final
- Sem acesso ao aparelho, requisito permanece bloqueado
- Hardware externo usa simulação e qualificação física separadas; ambas exigidas quando o perfil as inclui

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## QUAL-03 — Auditar distribuição, segurança, licenças e documentação do usuário

Issue [#70](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/70) · versão v1.0.0 · risco high · dependências: [#68](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/68). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Licenças GPL/MIT/LLVM e componentes terceiros | Planejado |
| Fontes correspondentes e SBOM | Planejado |
| Permissões e secrets | Planejado |
| Guia offline, recuperação, privacidade e suporte | Planejado |
| Assinatura/atestado e atualização | Planejado |

Validação exigida:

- Distribuição inclui avisos e fontes exigidas
- Nenhum secret está nos artefatos/logs
- Build de referência é reproduzível no nível declarado e suas fontes fixadas
- Manual corresponde às funções realmente validadas
- Auditoria não substitui os testes funcionais nem promete isolamento de código hostil

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## QUAL-04 — Validar gate final e preparar APK estável rastreável

Issue [#71](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/71) · versão v1.0.0 · risco high · dependências: [#69](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/69), [#70](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/70), [#37](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/37). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Issue de release v1.0.0 | Planejado |
| Evidências de cada filha | Planejado |
| Chave permanente e APK exato testado | Planejado |
| Release imutável em main protegida | Planejado |
| Rollback e notas de versão | Planejado |

Validação exigida:

- Todas as versões obrigatórias anteriores estão validadas
- Evidências pertencem ao mesmo commit/artefato de release ou equivalência demonstrada
- Mudança após validação invalida a aprovação
- Demonstrar gate de autorização/verificação e preparar candidato estável validado; publicação e encerramento após conferência pertencem à issue de versão #32

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## IMP-01 — Investigar e melhorar limites de rede do upstream

Issue [#72](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/72) · versão v1.1.0 · risco high · dependências: [#44](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/44). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| IPv6/ICMP e UDP além do backend limitado | Planejado |
| Half-close Wisp | Planejado |
| DNS placeholder e falhas de resolução | Planejado |
| Transporte direto como alternativa explícita | Planejado |

Validação exigida:

- Reproduzir cada limitação antes de propor correção
- Comparar protocolo e falhas antes/depois
- Se viável, implementar com testes de conformidade e regressão
- Se inviável sem mudar arquitetura/protocolo, registrar decisão e não anunciar suporte

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## IMP-02 — Reduzir retenção de RAM e picos de exportação/cache

Issue [#73](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/73) · versão v1.1.0 · risco high · dependências: [#62](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/62), [#43](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/43). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Memória guest liberada retida no host | Planejado |
| Cache HTTP Range ilimitado | Planejado |
| Import/export de disco inteiro em RAM | Planejado |
| Snapshots decodificados grandes | Planejado |

Validação exigida:

- Medir PSS/RSS e picos no mesmo aparelho antes/depois
- Implementar streaming/cache limitado quando seguro
- Dados permanecem idênticos sob interrupção
- Não anunciar balloon ou devolução de RAM sem implementação e medição específicas

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## IMP-03 — Reduzir bloqueios por syscalls longas e latência de IPC/9p

Issue [#74](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/74) · versão v1.1.0 · risco high · dependências: [#46](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/46), [#42](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/42), [#60](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/60). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Yield atrasado por syscall longa | Planejado |
| vsock/worker com kernel ocupado | Planejado |
| Cache fixo de atributos de mounts | Planejado |
| Wakeups e filas de mensagens | Planejado |

Validação exigida:

- Benchmark reproduzível mede latência, throughput e variabilidade
- Otimização preserva ordem, cancelamento e consistência
- Sem alteração de números de referência nem promessa universal
- Mudança fica condicionada a benefício medido no perfil móvel

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## IMP-04 — Melhorar recuperação de traps e depuração disponível

Issue [#75](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/75) · versão v1.1.0 · risco high · dependências: [#61](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/61). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Trap fatal termina sessão | Planejado |
| Recuperação a último snapshot confirmado | Planejado |
| Watchpoints/breakpoints limitados | Planejado |
| Diagnóstico sem dados sensíveis | Planejado |

Validação exigida:

- Trap injetado não é mascarado como execução válida
- Recuperação preserva somente estado comprovadamente consistente
- Medir custo de alternativas de watchpoint e não prometer hardware ausente
- Registrar limites irrecuperáveis

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## IMP-05 — Investigar desempenho de startup e fallbacks do emulador

Issue [#76](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/76) · versão v1.1.0 · risco high · dependências: [#63](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/63). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/README.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Código frio permanece interpretado | Planejado |
| Fallback FP/AdvSIMD | Planejado |
| Custo de caches e módulos JIT liberados | Planejado |
| Budget de energia e temperatura | Planejado |

Validação exigida:

- Medir workloads autorizados no mesmo ambiente e com repetições
- Otimizações preservam resultados do interpretador
- Assembly somente para gargalo demonstrado
- Não propor novos algoritmos criptográficos nem avaliar fragilidades; tratar apenas execução correta do código existente

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## EXP-01 — Qualificar protótipo WASI de programas executados pelo host

Issue [#77](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/77) · versão v1.2.0 · risco high · dependências: [#64](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/64), [#61](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/61). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/.agents/status.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| kwwasi e binfmt_misc | Planejado |
| Preview 0/1, sockets herdados e threads onde existentes | Planejado |
| Workers e memória compartilhada | Planejado |
| Limites de clocks/sinais/cwd/snapshot do protótipo | Planejado |

Validação exigida:

- Separar recursos de protótipo dos entregues na imagem estável
- Portar ou registrar impedimentos Android com evidência
- Validar cancelamento e arquivos binários sem executar conteúdo não confiável
- Não incluir em release estável sem cumprir todos os critérios do escopo aprovado

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.

## EXP-02 — Avaliar launcher FreeDOS e emulação aninhada experimental

Issue [#78](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/78) · versão v1.2.0 · risco high · dependências: [#67](https://github.com/aloisiocosta-professor/unkernel-android-native/issues/67). Fonte primária: [referência](https://github.com/pithings/unkernel/blob/0dbb368c2a11c609a415c4dba2f379e6925e1df6/.agents/status.md).

| Capacidades incluídas | Estado inicial |
|---|---|
| Launcher oculto FreeDOS | Planejado |
| QEMU i386 no convidado | Planejado |
| Display curses e estado salvo | Planejado |
| Limite de desempenho não validado no ARM64 upstream | Planejado |

Validação exigida:

- Usar imagem licenciada e autorizada
- Medir tempo/consumo no aparelho e preservar critérios de UX
- Somente habilitar se orçamento aprovado for atendido
- Caso inviável, manter experimento identificado e não alegar feature estável concluída

Também se aplicam os critérios cumulativos da issue de versão, a regressão dos incrementos anteriores e a política de evidência.
