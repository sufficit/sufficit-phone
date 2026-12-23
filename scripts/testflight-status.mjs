// Espera a Apple processar um build do Sufficit Phone e mostra os avisos dela.
// Uso: node scripts/testflight-status.mjs VERSAO BUILD (ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8 no ambiente)
import crypto from 'node:crypto';

const [version, build] = process.argv.slice(2);
if (!/^\d+\.\d+\.\d+$/.test(version ?? '') || !/^\d+(\.\d+){0,2}$/.test(build ?? '')) {
  console.error('uso: testflight-status.mjs VERSAO BUILD');
  process.exit(2);
}
const attempts = Number(process.env.ATTEMPTS ?? 40);
const interval = Number(process.env.INTERVAL_MS ?? 60000);
let key = process.env.ASC_KEY_P8.replace(/\\n/g, '\n');
if (!key.includes('BEGIN')) key = Buffer.from(key, 'base64').toString();
const encode = value => Buffer.from(JSON.stringify(value)).toString('base64url');

async function api(path) {
  const now = Math.floor(Date.now() / 1000);
  const data = encode({ alg: 'ES256', kid: process.env.ASC_KEY_ID, typ: 'JWT' }) + '.' +
    encode({ iss: process.env.ASC_ISSUER_ID, iat: now - 10, exp: now + 300, aud: 'appstoreconnect-v1' });
  const signature = crypto.sign('sha256', Buffer.from(data), { key, dsaEncoding: 'ieee-p1363' }).toString('base64url');
  const response = await fetch('https://api.appstoreconnect.apple.com/v1' + path,
    { headers: { Authorization: `Bearer ${data}.${signature}` }, signal: AbortSignal.timeout(60000) });
  if (!response.ok) throw new Error(`Apple respondeu HTTP ${response.status}`);
  return response.json();
}

async function check() {
  const app = (await api('/apps?filter[bundleId]=com.sufficit.phone')).data
    .find(a => a.attributes.bundleId === 'com.sufficit.phone');
  if (!app) return { state: 'APP_NOT_FOUND' };
  const upload = (await api(`/apps/${app.id}/buildUploads?limit=50`)).data.find(u =>
    u.attributes.cfBundleShortVersionString === version && u.attributes.cfBundleVersion === build)?.attributes.state;
  const builds = await api(`/builds?filter[app]=${app.id}&filter[version]=${build}` +
    '&filter[preReleaseVersion.platform]=IOS&include=preReleaseVersion');
  const record = builds.data.find(b => builds.included?.some(v =>
    v.id === b.relationships.preReleaseVersion.data.id && v.attributes.version === version));
  const state = upload?.state === 'FAILED' ? 'FAILED' : record?.attributes.processingState ?? 'NOT_VISIBLE';
  const beta = state === 'VALID' ? (await api(`/builds/${record.id}/buildBetaDetail`)).data.attributes.internalBuildState : undefined;
  return { state, beta, errors: upload?.errors ?? [], warnings: upload?.warnings ?? [] };
}

for (let attempt = 1; attempt <= attempts; attempt++) {
  let result;
  try { result = await check(); } catch (error) { result = { state: 'QUERY_ERROR', detail: error.message }; }
  console.log(`${version} (${build}): ${JSON.stringify(result)}`);
  for (const warning of result.warnings ?? []) console.log(`::warning::Apple: ${JSON.stringify(warning)}`);
  if (result.state === 'VALID') process.exit(0);
  if (['INVALID', 'FAILED'].includes(result.state)) {
    console.log(`::error::A Apple recusou o build: ${JSON.stringify(result.errors)}`);
    process.exit(1);
  }
  if (attempt < attempts) await new Promise(resolve => setTimeout(resolve, interval));
}
// O pacote ja foi entregue: um job vermelho aqui convidaria a reenviar.
console.log('::warning::A Apple ainda nao confirmou o build. Rode este workflow de novo; nao reenvie o pacote.');
