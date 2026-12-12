# Sign in with Astro: what Radar needs from the Astro side

For the Astro Social lane. Written 11 December 2026 (Phase 6 M2). Astro acts the way Google does: Astro Radar shows a **Sign in with Astro** button, the person lands on Astro's own page, signs in there and agrees, and Astro sends them back to Radar with proof of who they are. Radar never sees an Astro password, never holds Astro's `service_role` key, and never talks to Astro's database.

Radar's existing sign in (`auth.py`, `docs/SIGNIN-SETUP.md`: Astro's Supabase project directly, by email and password or Google) stays **off**. This replaces it. Signing in is optional on Radar and is never required for anything that works today.

## What Radar is

A static site on GitHub Pages (`https://astroradar.io/`, with a Spanish twin under `/es/`). There is no Radar server and no place to keep a secret, so Radar is a **public client**: it uses the authorization code flow with **PKCE (S256)** and has **no client secret**. Everything it holds lives in the visitor's own browser storage.

## What Radar needs (the contract)

OpenID Connect, authorization code with PKCE. If Astro builds it on its Supabase project's own OAuth server, or on something else, is Astro's call; Radar only needs the following to be true.

1. **A discovery document** at `<issuer>/.well-known/openid-configuration` giving `issuer`, `authorization_endpoint`, `token_endpoint`, `userinfo_endpoint`, `jwks_uri` and `revocation_endpoint`. Radar reads the endpoints from it, so nothing else is hard coded but the issuer.
2. **One client**, id `astro-radar` (Astro may choose another id; tell Radar which), type public, PKCE S256 required, no client secret, **exact** redirect URIs and no wildcards:
   - `https://astroradar.io/signin/`
   - `https://astroradar.io/es/signin/` (the Spanish twin of the same page)
   - for testing only, and to be removed after: `http://localhost:8000/signin/`
3. **Scopes**: `openid` and `profile`, and one Astro scope for Plus (called `astro.plus` here; Astro may name it). Nothing else is requested. In particular no email, no phone, no friends, no chats, no plans, no location.
4. **Claims** in the ID token (and from the userinfo endpoint), only these:
   - `sub`: a stable id for the person. The standard requires it; Radar checks that it is there and keeps nothing of it.
   - `name`: the display name.
   - `picture`: not used in this first version (Radar shows the name only); if Astro wants it shown, Radar adds the host to its image policy.
   - `astro_plus`: true or false, the Astro Plus state. Radar shows a small Plus mark and gives nothing for it.
   - `age_confirmed`: true only when the person has passed Astro's 18 and older check. Radar shows nothing of the account until it is true: only a note to finish in Astro, and Sign out. (This is the rule the present sign in already follows with `age_confirmed_at`.)
5. **`state` and `nonce`** are returned and checked by Radar; the ID token is signed (RS256 or ES256) and verified against the JWKS, and its `iss`, `aud` (the client id), `exp` and `nonce` are checked.
6. **Token lifetime**: access token one hour at most. A refresh token is optional for a public client; if Astro offers one it should rotate on use and end in seven days at most. Radar is happy to ask the person to sign in again every seven days: a short session is the point.
7. **CORS**: the token, userinfo, JWKS, discovery and revocation endpoints answer browser requests from `https://astroradar.io` (and only from it, plus `localhost:8000` while testing), because Radar calls them from the page.
8. **Sign out**: a revocation endpoint (RFC 7009) Radar can call from the browser with the token. Signing out of Radar removes Radar's copy and revokes the token; it does not sign the person out of Astro itself, and says so.
9. **Errors come back to the redirect URI** as `error` and `error_description` (`access_denied` when the person says no; a clear error when the age check is not passed). Radar shows its own plain sentence and a way back; it never shows the raw error.
10. **A staging client** (a second issuer or the same issuer with a test client) so Radar's tests and a first try on the live site do not touch real people's accounts.

## What Radar will read, keep and send

Reads: the five claims above. Nothing else is asked for, so nothing else can be read.

Keeps: in this browser only, under the key `radar.auth` (an access token, the ID token's claims it shows, and the expiry; the code verifier under `radar.auth-code-verifier` for the few seconds of the round trip). Sign out removes every `radar.auth*` key. The Privacy page says exactly this (`tests/test_info_pages.py` fails when the code keeps a new key that the page does not mention).

Sends: only to Astro's issuer origin, which is added to Radar's content security policy (`connect-src`) when sign in is on, and nowhere else. Radar has no server of its own, so no Astro data is ever passed to Radar's.

Never: the Astro password, the `service_role` key (the build already stops on any secret key), anything about chats, plans or friends, writes to Astro. A page that looks like Astro activity (counts, "friends watching") is never shown on Radar: Astro has no public API and is private by design.

What signing in gives on Radar today: the name and picture in the header and Your launches under the account menu (as the present sign in does). Nothing that works without it is taken away.

## What Radar built (11 December 2026, off until Astro answers)

- `src/account_oidc.js` and `src/signin_oidc.js` (built as `account.js` and `signin.js` in this mode) are a small OIDC client (about 150 lines, no library: the discovery fetch, PKCE, the redirect, the code exchange on `/signin/`, JWKS verification with Web Crypto, sign out). `vendor/supabase.js` is no longer needed in this mode.
- `auth.py` has a mode `astro` next to the present one (`auth.mode`, `auth.issuer` and `auth.client_id` in `data/config.json`, or `AUTH_MODE`, `AUTH_ISSUER`, `AUTH_CLIENT_ID`), the same off switch (`"on": false`), the build adds the issuer's origin to the policy only when on, and refuses a client secret anywhere in the config.
- Tests run against a mock Astro provider (`tests/mock_astro_oidc.mjs`, `tests/signin_astro.cjs`, `tests/test_signin_astro.py`: discovery, authorize, token, userinfo, JWKS, revocation), covering the happy path, a wrong `state` or `nonce`, an expired or badly signed token, a person who is not age confirmed, a denied consent, sign out, and the Spanish twin's redirect.
- The Privacy, About and Astro pages change their accounts wording only when it is on, as they do now.

## Questions for the Astro lane

1. The issuer URL and the discovery document's address.
2. The client id, and whether Astro will issue the staging client.
3. Whether a refresh token is offered to a public client, and its lifetime.
4. The host of `picture`, so Radar's image policy can allow it (or "no picture": then a planet initial is drawn).
5. The name of the Plus scope and claim.
6. When signing out on Radar should end the Astro session too (Radar's default: it does not).

## Done on the Astro side when

A person on `https://astroradar.io/signin/` taps Sign in with Astro, lands on Astro's page, signs in (or is already), agrees to share their name, picture and Plus state, and returns to Radar signed in; the same with a person not yet age confirmed, who returns to a note and no data; and every item in the contract above can be checked with `curl` and a browser. Until then Radar's sign in stays off.

## To turn it on (George, after the Astro lane has the client)

In `data/config.json` set `"auth": {"on": true, "mode": "astro", "issuer": "<the issuer>", "client_id": "<the client id>"}` (remove the Supabase `url` and `key`, or leave them: they are ignored in this mode). Nothing secret goes anywhere: the build stops on a client secret. The Spanish twin's return address `https://astroradar.io/es/signin/` must be registered with the client.
