# Contrato de tipos do kernel WebAssembly

Incremento das issues #2/#3/#36, empilhado sobre a prova M1 do PR #21. Não escolhe executor Android, não instancia o kernel e não implementa Linux no APK.

O scanner Rust passa a resolver a seção de tipos e os índices dos imports de função. O JSON inclui `function_signature.parameters` e `function_signature.results`, com tipos explícitos. O índice isolado não era suficiente para confrontar um adaptador Rust/JNI com o contrato do módulo.

## Limites e comportamento

- Módulo de até 64 MiB e até 4.096 imports, preservando os limites anteriores.
- Até 16.384 tipos, 256 parâmetros/resultados por vetor e 65.536 valores de tipos no total.
- Suporta tipos de função simples: i32, i64, f32, f64, v128, funcref e externref.
- Tipos GC/recursivos, referências tipadas e outras formas não reconhecidas são recusados explicitamente, sem inventário parcial. Isso não é uma alegação de suporte integral à especificação Wasm 3.0.
- Índices inexistentes, tipos duplicados/fora de ordem, metadados truncados e excesso de orçamento geram erro. Não há alocação da memória convidada.

O scanner continua sendo um inventariador limitado, não validador completo de instruções nem runtime. A compilação pelo V8 da referência permanece necessária para validar o módulo integral antes das comparações.

## Verificação independente pelo V8

`scripts/probe/signatures.cjs` lê independentemente os índices da seção de imports e compara também os limites/flags de memória com o JSON Rust. Para cada função, cria um adaptador mínimo usando **a seção de tipos e o índice originais**. Tenta ligá-lo a uma função Wasm sintética com a assinatura informada pelo Rust. O V8 rejeita uma assinatura incorreta por incompatibilidade de tipos.

São instanciadas somente funções/adaptadores sintéticos, nunca o kernel. Seus corpos são construídos pelo teste, sem instruções do convidado, e não são chamados. A memória do convidado não é alocada. Os testes negativos alteram parâmetros, resultados, índice e limites de memória para comprovar que o oráculo detecta discrepâncias, inclusive quando o índice parece válido.

O workflow `Wasm engine probe` testa Rust/Clippy, executa os testes Node, verifica tamanho/hash do módulo fixado, compara o scanner com o V8 e preserva os relatórios completos como artefatos. O resumo do job informa quantas assinaturas foram verificadas. O arquivo histórico `probes/results/reference-v8.json` corresponde à prova anterior; a evidência deste incremento é a execução associada ao novo commit.

## O que ainda falta

Os limites de memória aqui são metadados do binário, não um orçamento aprovado para o Moto G15. A compatibilidade de tipos não prova JSPI/continuações dentro de um executor Rust/Android. Ainda é necessário comprovar memória, troca real de tarefas, reentrada, temporizadores, cancelamento e execução do kernel no executor incorporado antes de selecioná-lo. Não substituir imports desconhecidos por respostas fictícias.

Fonte de codificação: [especificação binária de tipos WebAssembly](https://webassembly.github.io/spec/core/binary/types.html). O módulo de referência continua fixado em `probes/upstream.json`; reconciliar esse commit com a baseline do plano permanece em #36.
