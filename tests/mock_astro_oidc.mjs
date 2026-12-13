// A mock of Astro as an OpenID Connect provider (docs/SIGNIN-ASTRO.md), for tests/signin_astro.cjs: node tests/mock_astro_oidc.mjs 8304
// Discovery, authorize (answers with a redirect back at once, as a signed in person who agrees), token (PKCE S256 checked, one use codes, no
// client secret accepted), JWKS (ES256), revocation, CORS for the browser. POST /__mock/scenario {mode} picks what the next sign in does:
//   ok, plus, minor (age not confirmed), denied, badstate, badnonce, badsig (signed by another key), expired, wrongaud, wrongiss
// GET /__mock/log shows what it was asked; POST /__mock/reset clears it.
import http from 'node:http';
import crypto from 'node:crypto';

const PORT = +process.argv[2] || 8304, BASE = `http://127.0.0.1:${PORT}`, CLIENT = 'astro-radar';
const good = crypto.generateKeyPairSync('ec', { namedCurve: 'P-256' }), other = crypto.generateKeyPairSync('ec', { namedCurve: 'P-256' });
const jwk = { ...good.publicKey.export({ format: 'jwk' }), kid: 'k1', use: 'sig', alg: 'ES256' };
const b64 = (b) => Buffer.from(b).toString('base64url');
const sign = (claims, key = good.privateKey) => {
  const h = b64(JSON.stringify({ alg: 'ES256', typ: 'JWT', kid: 'k1' })), p = b64(JSON.stringify(claims));
  return h + '.' + p + '.' + b64(crypto.sign('sha256', Buffer.from(h + '.' + p), { key, dsaEncoding: 'ieee-p1363' }));
};
let mode = 'ok', codes = new Map(), log = [], seq = 0;
const reset = () => { mode = 'ok'; codes = new Map(); log = []; };

const cors = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'Content-Type, Accept', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS' };
const send = (res, code, body, extra = {}) => { res.writeHead(code, { 'Content-Type': 'application/json', ...cors, ...extra }); res.end(typeof body === 'string' ? body : JSON.stringify(body)); };
const readBody = (req) => new Promise((r) => { let d = ''; req.on('data', (c) => (d += c)); req.on('end', () => r(d)); });

http.createServer(async (req, res) => {
  const u = new URL(req.url, BASE);
  if (req.method === 'OPTIONS') return send(res, 204, '');
  if (u.pathname === '/.well-known/openid-configuration') {
    return send(res, 200, { issuer: BASE, authorization_endpoint: BASE + '/authorize', token_endpoint: BASE + '/token', userinfo_endpoint: BASE + '/userinfo',
      jwks_uri: BASE + '/jwks', revocation_endpoint: BASE + '/revoke', scopes_supported: ['openid', 'profile', 'astro.plus'], code_challenge_methods_supported: ['S256'] });
  }
  if (u.pathname === '/jwks') return send(res, 200, { keys: [jwk] });
  if (u.pathname === '/__mock/scenario' && req.method === 'POST') { mode = JSON.parse((await readBody(req)) || '{}').mode || 'ok'; return send(res, 200, { mode }); }
  if (u.pathname === '/__mock/reset') { reset(); return send(res, 200, {}); }
  if (u.pathname === '/__mock/log') return send(res, 200, log);
  if (u.pathname === '/authorize') {
    const q = u.searchParams, ru = q.get('redirect_uri') || '';
    const bad = q.get('client_id') !== CLIENT || q.get('response_type') !== 'code' || q.get('code_challenge_method') !== 'S256' || !q.get('code_challenge')
      || !q.get('state') || !q.get('nonce') || !/^http:\/\/127\.0\.0\.1:\d+\/(es\/)?signin\/$/.test(ru) || !/\bopenid\b/.test(q.get('scope') || '');
    log.push({ at: 'authorize', bad, scope: q.get('scope'), redirect_uri: ru });
    if (bad) return send(res, 400, { error: 'invalid_request' });
    const back = new URL(ru);
    if (mode === 'denied') { back.searchParams.set('error', 'access_denied'); back.searchParams.set('state', q.get('state')); }
    else {
      const code = 'c' + ++seq + '_' + crypto.randomBytes(6).toString('hex');
      codes.set(code, { challenge: q.get('code_challenge'), nonce: q.get('nonce'), ru, mode });
      back.searchParams.set('code', code); back.searchParams.set('state', mode === 'badstate' ? 'not-the-state' : q.get('state'));
    }
    res.writeHead(302, { Location: back.toString() }); return res.end();
  }
  if (u.pathname === '/token' && req.method === 'POST') {
    const f = new URLSearchParams(await readBody(req)), c = codes.get(f.get('code'));
    log.push({ at: 'token', fields: [...f.keys()].sort(), origin: req.headers.origin || null });
    if (f.has('client_secret')) return send(res, 400, { error: 'invalid_client' });
    if (!c || f.get('grant_type') !== 'authorization_code' || f.get('client_id') !== CLIENT || f.get('redirect_uri') !== c.ru) return send(res, 400, { error: 'invalid_grant' });
    codes.delete(f.get('code'));  // one use
    if (b64(crypto.createHash('sha256').update(f.get('code_verifier') || '').digest()) !== c.challenge) return send(res, 400, { error: 'invalid_grant', error_description: 'PKCE' });
    const now = Math.floor(Date.now() / 1000);
    const claims = { iss: c.mode === 'wrongiss' ? 'https://evil.example' : BASE, aud: c.mode === 'wrongaud' ? 'someone-else' : CLIENT, sub: 'u_123', iat: now,
      exp: c.mode === 'expired' ? now - 3600 : now + 3600, nonce: c.mode === 'badnonce' ? 'other' : c.nonce, name: c.mode === 'minor' ? 'Young Person' : 'Sky Watcher',
      astro_plus: c.mode === 'plus', age_confirmed: c.mode !== 'minor' };
    return send(res, 200, { token_type: 'Bearer', access_token: 'at_' + crypto.randomBytes(8).toString('hex'), expires_in: 3600,
      id_token: sign(claims, c.mode === 'badsig' ? other.privateKey : good.privateKey) });
  }
  if (u.pathname === '/revoke' && req.method === 'POST') { const f = new URLSearchParams(await readBody(req)); log.push({ at: 'revoke', token: f.get('token'), client_id: f.get('client_id') }); return send(res, 200, {}); }
  send(res, 404, { error: 'not found' });
}).listen(PORT, '127.0.0.1', () => console.log('mock Astro OIDC on ' + BASE));
