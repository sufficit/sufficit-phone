#!/usr/bin/env python3
"""Prepara build-ios-app/: linphone-iphone 6.2.4 com a identidade Sufficit Phone.

Igual ao prepare-android.py: parte sempre do código original (git checkout),
troca identificador, grupos de app, nome exibido, versão e ícone, e aplica
ios/overlay por cima. Assinatura (Team ID) vem de SUFFICIT_IOS_TEAM_ID.
"""
import os, pathlib, shutil, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = ROOT / 'build-ios-app'
TAG = '6.2.4'
VERSION = os.environ.get('SUFFICIT_IOS_VERSION', '0.1.0')
BUILD = os.environ.get('SUFFICIT_IOS_BUILD', '1')
TEAM = os.environ.get('SUFFICIT_IOS_TEAM_ID', '')
BUNDLE = 'com.sufficit.phone'

if not APP.exists():
    subprocess.run(['git', 'clone', '--depth', '1', '--branch', TAG,
                    'https://github.com/BelledonneCommunications/linphone-iphone.git', str(APP)], check=True)
subprocess.run(['git', '-C', str(APP), 'checkout', '--', '.'], check=True)
subprocess.run(['git', '-C', str(APP), 'clean', '-fdq'], check=True)

def edit(rel, pairs):
    p = APP / rel
    s = p.read_text()
    for a, b in pairs:
        s = s.replace(a, b)
    p.write_text(s)

ids = [('group.org.linphone.phone', 'group.' + BUNDLE),
       ('org.linphone.phone', BUNDLE)]
for rel in ['Shared.xcconfig', 'Linphone/Linphone.entitlements', 'Linphone/Info.plist',
            'linphoneExtension/linphoneExtension.entitlements',
            'msgNotificationService/msgNotificationService.entitlements']:
    edit(rel, ids)

# O filtro de notificacoes (com.apple.developer.usernotifications.filtering) exige liberacao
# da Apple. Ate ela sair, fica fora do build; SUFFICIT_IOS_NOTIFICATION_FILTERING=1 o mantem.
if os.environ.get('SUFFICIT_IOS_NOTIFICATION_FILTERING') != '1':
    import re
    ent = APP / 'msgNotificationService/msgNotificationService.entitlements'
    t = ent.read_text()
    t2 = re.sub(r'\s*<key>com\.apple\.developer\.usernotifications\.filtering</key>\s*<(true|false)\s*/>', '', t)
    if t2 == t and 'usernotifications.filtering' in t:
        raise SystemExit('nao consegui remover usernotifications.filtering (upstream mudou?)')
    ent.write_text(t2)

pbx = 'LinphoneApp.xcodeproj/project.pbxproj'
edit(pbx, ids + [
    ('INFOPLIST_KEY_CFBundleDisplayName = Linphone;', 'INFOPLIST_KEY_CFBundleDisplayName = "Sufficit Phone";'),
    ('MARKETING_VERSION = 6.2.4;', f'MARKETING_VERSION = {VERSION};'),
    ('CURRENT_PROJECT_VERSION = 2;', f'CURRENT_PROJECT_VERSION = {BUILD};'),
    ('DEVELOPMENT_TEAM = Z2V957B3D6;', f'DEVELOPMENT_TEAM = {TEAM};' if TEAM else 'DEVELOPMENT_TEAM = "";'),
])

# --- Login Sufficit obrigatorio -------------------------------------------------------------
def patch_once(rel, old, new):
    f = APP / rel
    t = f.read_text()
    if old not in t:
        raise SystemExit(f'ancora nao encontrada em {rel}: {old[:60]!r} (upstream mudou?)')
    f.write_text(t.replace(old, new, 1))

# 1) Arquivos novos entram no alvo Linphone (o grupo nao e sincronizado), ao lado do SplashScreen.swift.
def add_sources(names):
    t = (APP / pbx).read_text()
    anchor_build = 'D7A03FC62ACC458A0081A588 /* SplashScreen.swift in Sources */ = {isa = PBXBuildFile; fileRef = D7A03FC52ACC458A0081A588 /* SplashScreen.swift */; };\n'
    anchor_ref = 'D7A03FC52ACC458A0081A588 /* SplashScreen.swift */ = {isa = PBXFileReference; fileEncoding = 4; lastKnownFileType = sourcecode.swift; path = SplashScreen.swift; sourceTree = "<group>"; };\n'
    anchor_group = '\t\t\t\tD7A03FC52ACC458A0081A588 /* SplashScreen.swift */,\n'
    anchor_phase = '\t\t\t\tD7A03FC62ACC458A0081A588 /* SplashScreen.swift in Sources */,\n'
    for a in (anchor_build, anchor_ref, anchor_group, anchor_phase):
        if t.count(a) != 1:
            raise SystemExit('ancora do pbxproj nao encontrada ou duplicada: ' + a[:70])
    for i, n in enumerate(names):
        ref, bf = f'5F1C0A{i:02d}0000000000000001', f'5F1C0A{i:02d}0000000000000002'
        t = t.replace(anchor_build, anchor_build + f'\t\t{bf} /* {n} in Sources */ = {{isa = PBXBuildFile; fileRef = {ref} /* {n} */; }};\n', 1)
        t = t.replace(anchor_ref, anchor_ref + f'\t\t{ref} /* {n} */ = {{isa = PBXFileReference; fileEncoding = 4; lastKnownFileType = sourcecode.swift; path = {n}; sourceTree = "<group>"; }};\n', 1)
        t = t.replace(anchor_group, anchor_group + f'\t\t\t\t{ref} /* {n} */,\n', 1)
        t = t.replace(anchor_phase, anchor_phase + f'\t\t\t\t{bf} /* {n} in Sources */,\n', 1)
    (APP / pbx).write_text(t)

add_sources(['SufficitAuth.swift', 'SufficitLoginView.swift', 'SufficitPresence.swift'])

# 2) Sem conta: tela de login Sufficit em vez do assistente SIP manual.
patch_once('Linphone/LinphoneApp.swift',
           '\t\t\t\t\t\tAssistantView()\n',
           '\t\t\t\t\t\tSufficitLoginView()\n')
# O Welcome upstream leva ao assistente SIP: pula direto para o login.
patch_once('Linphone/LinphoneApp.swift',
           '\t\t!sharedMainViewModel.welcomeViewDisplayed\n',
           '\t\tfalse\n')
# Sessao Sufficit retomada ja na abertura, mesmo com conta SIP configurada.
patch_once('Linphone/LinphoneApp.swift',
           '\tfunc application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {\n',
           '\tfunc application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {\n\t\tSufficitAuth.shared.start()\n')
# 3) Menu lateral: "Adicionar uma conta" leva ao login Sufficit (nunca ao SIP manual).
patch_once('Linphone/UI/Main/Fragments/SideMenu.swift',
           '\t\t\t\t\t\t\tisShowLoginFragment = true\n',
           '\t\t\t\t\t\t\tSufficitAuth.shared.login()\n')

# 4) Limite de contas: [ui] max_account (0 = sem limite) vem do provisionamento. Com o limite atingido
#    o "Adicionar uma conta" some do menu (a chave existe no upstream, mas nada a usava).
patch_once('Linphone/UI/Main/Fragments/SideMenu.swift',
           '\t\t\t\t\tHStack {\n\t\t\t\t\t\tImage("plus-circle")\n',
           '\t\t\t\t\tif AppServices.corePreferences.maxAccountsCount == 0 || CoreContext.shared.accounts.count < AppServices.corePreferences.maxAccountsCount {\n'
           '\t\t\t\t\tHStack {\n\t\t\t\t\t\tImage("plus-circle")\n')
patch_once('Linphone/UI/Main/Fragments/SideMenu.swift',
           '\t\t\t\t\t\t\tSufficitAuth.shared.login()\n\t\t\t\t\t\t}\n\t\t\t\t\t}\n',
           '\t\t\t\t\t\t\tSufficitAuth.shared.login()\n\t\t\t\t\t\t}\n\t\t\t\t\t}\n\t\t\t\t\t}\n')

# 5) Discagem simples: liga sempre pelo ramal provisionado; nunca mostra servidores/enderecos SIP
#    nem o diretorio linphone.org.
patch_once('Linphone/Core/CorePreferences.swift',
           '\t\tget { _hideSipAddresses }\n',
           '\t\tget { true } // Sufficit: nunca mostrar servidores SIP ao usuario\n')
patch_once('Linphone/Core/CorePreferences.swift',
           '\t\t\tlet raw = config.getString(section: "ui", key: "contacts_filter", defaultString: "")\n\t\t\treturn safeString(raw, defaultValue: "")\n',
           '\t\t\t_ = config // Sufficit: qualquer dominio SIP (sem filtro do diretorio linphone.org)\n\t\t\treturn "*"\n')

# 6) Disponibilidade no menu lateral, acima de Configuracoes.
patch_once('Linphone/UI/Main/Fragments/SideMenu.swift',
           '\t\t\t\t\t\tSideMenuEntry(\n\t\t\t\t\t\t\ticonName: "gear",\n',
           '\t\t\t\t\t\tSufficitPresenceEntry()\n\t\t\t\t\t\t\n\t\t\t\t\t\tSideMenuEntry(\n\t\t\t\t\t\t\ticonName: "gear",\n')

# 7) Permissoes: so o que os perfis App Store da Sufficit liberam (sem o grupo do Linphone nem chaves de macOS).
import plistlib
def edit_entitlements(rel, fn):
    f = APP / rel
    d = plistlib.loads(f.read_bytes())
    fn(d)
    f.write_bytes(plistlib.dumps(d, sort_keys=False))

def app_entitlements(d):
    for k in ('com.apple.developer.aps-environment', 'com.apple.security.app-sandbox',
              'com.apple.security.files.user-selected.read-only'):
        d.pop(k, None)
    k = 'com.apple.security.application-groups'
    d[k] = [g for g in d[k] if g.startswith('group.' + BUNDLE)]
    d['aps-environment'] = 'production' if os.environ.get('SUFFICIT_IOS_DISTRIBUTION') == '1' else 'development'

edit_entitlements('Linphone/Linphone.entitlements', app_entitlements)

# 8) Nada do Firebase do Linphone (relatorios de falha iriam para o projeto deles) nem do codigo de
#    exportacao de criptografia, que pertence ao app deles. NO repete a declaracao feita no App Store
#    Connect em 23/12/2026: algoritmos padrao, sem distribuicao na Franca, nenhum documento exigido.
#    Refazer a declaracao antes de distribuir na Franca ou de mudar a criptografia do app.
def drop(t, piece):
    if piece not in t:
        raise SystemExit(f'ancora do pbxproj nao encontrada: {piece[:60]!r} (upstream mudou?)')
    return t.replace(piece, '')

t = (APP / pbx).read_text()
t = drop(t, '\t\t\t\t\t"USE_CRASHLYTICS=1",\n')
t = drop(t, ' -DUSE_CRASHLYTICS')
t = drop(t, '\\"${BUILD_DIR%/Build/*}/SourcePackages/checkouts/firebase-ios-sdk/Crashlytics/run\\"\\n')
declared = 'INFOPLIST_KEY_ITSAppUsesNonExemptEncryption = '
drop(t, declared + 'YES;')  # so confere que a ancora existe
t = t.replace(declared + 'YES;', declared + 'NO;')
t = drop(t, '\t\t\t\tINFOPLIST_KEY_ITSEncryptionExportComplianceCode = "b5cb085f-772a-4a4f-8c77-5d1332b1f93f";\n')
t = t.replace('INFOPLIST_KEY_NSCalendarsWriteOnlyAccessUsageDescription = "";',
              'INFOPLIST_KEY_NSCalendarsWriteOnlyAccessUsageDescription = "Add scheduled meetings to your calendar";')

# 9) Distribuicao: assinatura manual, um perfil por alvo (os pacotes Swift ficam sem perfil).
PROFILES = {BUNDLE: 'Sufficit Phone App Store'}
PROFILES.update({f'{BUNDLE}.{x}': f'Sufficit Phone App Store {x}'
                 for x in ('linphoneExtension', 'msgNotificationService', 'intentsExtension')})
if os.environ.get('SUFFICIT_IOS_DISTRIBUTION') == '1':
    import re
    if not TEAM:
        raise SystemExit('SUFFICIT_IOS_TEAM_ID obrigatorio para distribuicao')
    signed = []
    def sign(m):
        b = m.group(0)
        bid = re.search(r'PRODUCT_BUNDLE_IDENTIFIER = "?([\w.]+)"?;', b)
        if not bid or bid.group(1) not in PROFILES:
            return b
        b = re.sub(r'\t*(CODE_SIGN_IDENTITY|PROVISIONING_PROFILE_SPECIFIER)( = |\[)[^\n]*\n', '', b)
        signed.append(bid.group(1))
        return b.replace('CODE_SIGN_STYLE = Automatic;',
                         'CODE_SIGN_STYLE = Manual;\n\t\t\t\tCODE_SIGN_IDENTITY = "Apple Distribution";\n'
                         f'\t\t\t\tPROVISIONING_PROFILE_SPECIFIER = "{PROFILES[bid.group(1)]}";', 1)
    t = re.sub(r'isa = XCBuildConfiguration;.*?\n\t\t\};', sign, t, flags=re.S)
    if sorted(signed) != sorted(list(PROFILES) * 2) or t.count('CODE_SIGN_STYLE = Manual;') != 8:
        raise SystemExit(f'assinatura nao aplicada a todos os alvos: {signed}')
(APP / pbx).write_text(t)

overlay = ROOT / 'ios' / 'overlay'
for f in overlay.rglob('*'):
    if f.is_file():
        dst = APP / f.relative_to(overlay)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)
print(f'build-ios-app pronto: {BUNDLE} {VERSION} ({BUILD}) team={TEAM or "-"}')
