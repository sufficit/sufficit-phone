# Sufficit Phone para iPhone

O [plano de build iOS completo em Linux](PLAN-IOS-LINUX-FULL-APP.md) reúne o diagnóstico, as referências upstream e os checkpoints de implementação e teste.
O [plano da primeira distribuição iOS](PLAN-IOS-FIRST-DISTRIBUTION.md) registra o archive de dispositivo, o estado do App Store Connect e o ponto de retomada.

Base: `linphone-iphone` 6.2.4 (SDK via Swift Package), adaptado por
`scripts/prepare-ios.py` (mesma ideia do Android: parte sempre do código
original e aplica `ios/overlay`).

- Identificador: `com.sufficit.phone`; grupos `group.com.sufficit.phone.*`.
- Nome exibido: Sufficit Phone; ícone B (`branding/icon/sufficit-phone-light.svg`).
- Equipe Apple para publicação: Felipe Almeman (`3V4M2V36PY`), conforme a decisão vigente registrada no plano de distribuição.

## Pendências para assinar e distribuir (TestFlight)
Na conta Apple (developer.apple.com / App Store Connect):
1. App ID `com.sufficit.phone` (+ extensões `.linphoneExtension`,
   `.msgNotificationService`, `.intentsExtension`) com Push Notifications,
   App Groups e Associated Domains.
2. App Groups `group.com.sufficit.phone.msgNotification` e
   `group.com.sufficit.phone.linphoneExtension`.
3. Chave da API do App Store Connect (.p8, Key ID, Issuer ID) para o CI.
4. Chave APNs (.p8) para push de chamadas (VoIP/PushKit).
5. Secrets no GitHub: `APPLE_TEAM_ID`, `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8`, `APPLE_DIST_P12_B64`, `APPLE_DIST_P12_PASSWORD` e `IOS_PROFILES_TGZ_B64` (tar.gz dos quatro perfis App Store).

Envio: workflow manual **iOS TestFlight** (`testflight-ios.yml`), somente na `main`, em Mac do GitHub (imagem `xcode-27`, Xcode 27.2). O envio recusa pacotes com SDK anterior ao iOS 27, que a Apple exige a partir de abril de 2027.

## Já no código (overlay)
- Login Sufficit obrigatório (`ios/overlay/Linphone/SufficitAuth.swift`, `SufficitLoginView.swift`): OAuth PKCE com redirect loopback, refresh token no Keychain, registro da instalação, espera do ramal (botão "Abrir Meu Provisionamento", sem indicador de carregamento), provisionamento de uso único, heartbeat `ios` e NOTIFY `check-sync`.
- O Welcome e "Adicionar conta" levam ao login Sufficit, não ao assistente SIP manual (patches em `scripts/prepare-ios.py`, que aborta se o upstream divergir).

- Discagem simples: `hide_sip_addresses` sempre ligado e filtro de contatos `*` (sem diretório linphone.org nem endereços SIP), ligando pelo ramal provisionado.
- Limite de contas: `[ui] max_account` (0 = sem limite) do provisionamento esconde "Adicionar uma conta" quando atingido.
- Disponibilidade (`SufficitPresence.swift`): "Disponível" / "Não perturbe" no menu lateral, enviada ao PBX pela API de presença do EndPoints (dispositivo `pjsip`); em "Não perturbe" o app também recusa chamadas que chegarem.

## A fazer
Assinatura de distribuição, envio ao TestFlight e teste em iPhone real, incluindo chamadas com tela bloqueada via push APNs.
