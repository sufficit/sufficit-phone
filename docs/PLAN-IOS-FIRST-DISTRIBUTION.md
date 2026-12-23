# Primeira distribuição do Sufficit Phone para iPhone

Distribuir o Sufficit Phone pelo TestFlight e depois pela App Store no Brasil. A assinatura e o envio rodam no GitHub, conforme [IOS.md](IOS.md). O trabalho de compilação em Linux segue no [plano de build iOS em Linux](PLAN-IOS-LINUX-FULL-APP.md).

**Decisão de publicação.** Por enquanto, publicar o Phone pela equipe **Felipe Almeman** (`3V4M2V36PY`). A Apple aceitou a solicitação de inscrição da Sufficit em 07/12/2026. O e-mail orientou a concluir o contrato e o pagamento. Em 09/12/2026, o portal da Apple ainda mostrava a associação da Sufficit como **Pendente**.

1. Concluído — Preparar a fonte de um commit em diretório temporário no Mac autorizado, conferir a configuração de dispositivo e produzir o archive para iPhoneOS.
2. Concluído — App IDs, perfis App Store e IPA assinado, pelo workflow `testflight-ios.yml` em máquina do GitHub.
3. Parcial — Ficha criada e pacotes entregues ao TestFlight: 0.2.9 (1.4) em 22/12/2026 e 0.2.9 (3.3), com o SDK iOS 27.2, em 23/12/2026. Falta testar login, provisionamento, chamadas e toque com tela bloqueada em iPhone.
4. Pendente — Completar a ficha, enviar para revisão e confirmar disponibilidade pública no Brasil após aprovação.

As seções abaixo registram a preparação, até 09/12/2026.

## Retomada

1. Em [Certificates, Identifiers & Profiles](https://developer.apple.com/account/resources/identifiers/list), abrir a equipe `3V4M2V36PY` com acesso autorizado. Pedir ao Felipe que confirme o acesso ou registre os IDs e gere os perfis se a sessão atual continuar bloqueada.
2. Usar os quatro Bundle IDs da tabela abaixo. Antes de gerar os perfis, conferir as capacidades por target, o uso dos App Groups e o entitlement de filtragem de notificações descrito em **Evidência de assinatura**. Revisar também Firebase, Crashlytics e a configuração de APNs para chamadas. A configuração pretendida está em [IOS.md](IOS.md).
3. Quando `com.sufficit.phone` aparecer na lista de IDs do pacote, criar a ficha **Sufficit Phone** em **Apps → Novo app** no [App Store Connect](https://appstoreconnect.apple.com/apps), na equipe Felipe Almeman. Conferir nessa ficha a versão e o número de build a usar no envio.
4. Preparar o build de distribuição a partir do commit escolhido, assinar o app e as extensões com os perfis correspondentes, validar a assinatura do IPA e carregar no TestFlight. Registrar o processamento e os resultados em aparelho real antes de submeter à revisão.

Para abrir uma nova sessão, use este pedido:

> Retome a primeira distribuição iOS do Sufficit Phone pelo plano em `/mnt/sufficit/sufficit-phone/docs/PLAN-IOS-FIRST-DISTRIBUTION.md`. Use a equipe Felipe Almeman (`3V4M2V36PY`). Comece verificando o acesso aos App IDs e perfis e a disponibilidade de `com.sufficit.phone` no formulário Novo app.

## Estado dos portais

| Verificação | Evidência |
| --- | --- |
| App Store Connect inicial | A lista da equipe Felipe Almeman não mostrou uma ficha Sufficit Phone. **Apps → Novo app** abriu o modal **Atualização de contrato** e não exibiu o formulário. A página também mostrou um aviso sobre o contrato de apps pagos em **Negócios**. |
| App Store Connect em 09/12/2026 | A extensão Genius confirmou a equipe Felipe Almeman e abriu o formulário **Novo app**. Após o carregamento, a lista **ID do pacote** não ofereceu `com.sufficit.phone`. A verificação não criou uma ficha. |
| Apple Developer em 09/12/2026 | O link **Certificados, identificadores e perfis** do próprio formulário retornou `Unable to find a team with the given Team ID '6U897K34FM' to which you belong`. Esse ID difere de `3V4M2V36PY`. A sessão não conseguiu consultar nem registrar os IDs ou emitir perfis para a equipe do Felipe. |
| CI do repositório | O [workflow iOS](../.github/workflows/build-ios-app.yml) gera um ZIP do app para simulador, sem assinatura. O archive ARM64 de dispositivo abaixo foi gerado separadamente no Mac de CI. |

## Ambiente de compilação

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

Na primeira consulta ao Apple Developer, a sessão havia retornado `Access Unavailable`. O erro observado em 09/12/2026 está registrado em **Estado dos portais**.
