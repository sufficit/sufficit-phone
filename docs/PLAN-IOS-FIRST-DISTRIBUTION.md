# Primeira distribuição do Sufficit Phone para iPhone

Objetivo: gerar e verificar o build de dispositivo do Sufficit Phone, distribuí-lo pelo TestFlight e preparar a disponibilidade pública no Brasil. Usar Xcode no Mac de CI como caminho imediato. O plano de build em Linux continua em [PLAN-IOS-LINUX-FULL-APP.md](PLAN-IOS-LINUX-FULL-APP.md).

1. Concluído — Preparar a fonte de um commit em diretório temporário no Mac autorizado, conferir a configuração de dispositivo e produzir o archive para iPhoneOS.
2. Bloqueado pelos perfis de distribuição — Confirmar App IDs, entitlements e perfis de distribuição do Phone na equipe Apple indicada em [IOS.md](IOS.md). Assinar e verificar os produtos do archive.
3. Pendente — Confirmar a ficha no App Store Connect, carregar o IPA no TestFlight e verificar o build processado. Testar login, provisionamento, chamadas e toque com tela bloqueada em iPhone.
4. Pendente — Completar a ficha, enviar para revisão e confirmar disponibilidade pública no Brasil após aprovação.

O host de CI respondeu com Xcode 26.6, SDK iPhoneOS 26.5 e 79 GiB livres. A compilação inicial usa o commit `820f7a884` e os valores padrão de versão e build (`0.1.0` e `1`). Esses valores servem ao archive local. A versão e o número para upload devem ser conferidos no App Store Connect.

## Evidência de assinatura

O chaveiro do Mac apresenta a identidade Apple Distribution da equipe `3V4M2V36PY` (Felipe Almeman). Foram decodificados 17 perfis instalados. Nenhum corresponde a `com.sufficit.phone` ou aos App IDs de `intentsExtension`, `linphoneExtension` e `msgNotificationService`.

A árvore preparada ainda declara o App Group upstream `group.belledonne-communications.linphone` no app principal. A extensão de serviço de notificações também declara `com.apple.developer.usernotifications.filtering`, que [exige permissão da Apple](https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.developer.usernotifications.filtering). A configuração de assinatura deverá validar a autorização dessa capacidade e o uso de grupos compatíveis com a equipe.

A compilação de diagnóstico usa o simulador apenas como referência histórica. No Mac foi selecionado `iphoneos26.5` e o destino genérico iOS de dispositivo. O SDK Linphone 5.5.39 entrou no cache do Mac após conferência, nos dois hosts, do SHA-256 publicado pelo SwiftPM (`2bf5832c0a9171cc05941a1108441bd82186d0c62f5436b39535a364718029b2`). Na árvore temporária, a etapa de envio de símbolos do Firebase Crashlytics foi substituída por uma mensagem local. As configurações Firebase presentes no upstream precisam de revisão para a distribuição.

## Validação do archive de dispositivo

O Xcode retornou `ARCHIVE SUCCEEDED` em 05/12/2026. O archive contém:

| Bundle | Plataforma | Arquitetura | iOS mínimo declarado |
| --- | --- | --- | --- |
| `com.sufficit.phone` | iPhoneOS | ARM64 | 15.0 |
| `com.sufficit.phone.intentsExtension` | iPhoneOS | ARM64 | 26.2 |
| `com.sufficit.phone.linphoneExtension` | iPhoneOS | ARM64 | 15.0 |
| `com.sufficit.phone.msgNotificationService` | iPhoneOS | ARM64 | 15.0 |

A arquitetura e a plataforma dos executáveis foram verificadas com `lipo` e `vtool`. Os quatro produtos têm versão `0.1.0`, build `1`. A diferença do iOS mínimo da extensão de intents precisa ser validada em aparelho antes de declarar a faixa de compatibilidade do produto. O archive foi gerado com assinatura desabilitada e não foi submetido à Apple.

Cópia local: `/mnt/workspaces/sufficit/artifacts/sufficit-phone-ios-820f7a884/SufficitPhone-0.1.0-1-unsigned.xcarchive.zip`. SHA-256: `de3d9d5ae8b831a092b5f8c513cceb495828f46c421ffc22d726bf9065c9d12b`. A cópia conferiu com o hash calculado no Mac e passou na verificação de integridade do ZIP.

Para retomar a assinatura, confirmar na equipe Apple a configuração dos quatro App IDs e disponibilizar os perfis App Store compatíveis com a identidade instalada. Confirmar também a ficha do app no App Store Connect e revisar os entitlements e a configuração de telemetria antes de distribuir.

Em 05/12/2026, a exportação local do archive foi testada com `xcodebuild -exportArchive -allowProvisioningUpdates`, método `app-store-connect`, destino `export` e equipe `3V4M2V36PY`. O Xcode retornou `No Accounts` e `No profiles` para os quatro App IDs (código 70). Nenhum IPA foi exportado. Na consulta de metadados do repositório do Phone não havia secrets ou variáveis Apple registradas nem um ambiente GitHub configurado.

A sessão de Hugo Deco no Chrome, consultada pela extensão Genius, abriu a lista de apps do App Store Connect da equipe de Felipe Almeman. A busca nessa lista não encontrou uma ficha com o nome Sufficit Phone. No portal Apple Developer, a mesma sessão recebeu `Access Unavailable` ao abrir `Certificates, Identifiers & Profiles`. A confirmação dos App IDs e a emissão dos perfis dependem de um usuário que consiga abrir essa área na equipe.

A tentativa de abrir a criação de uma ficha em **Apps → Novo app** na equipe Felipe Almeman foi bloqueada pelo modal **Atualização de contrato**. A Apple exige que o titular revise e aceite o contrato atualizado do Programa Apple Developer no portal do titular para enviar novos apps. A página também indica atualização do contrato de apps pagos em **Negócios**. O formulário de criação não foi apresentado e nenhuma ficha foi criada.
