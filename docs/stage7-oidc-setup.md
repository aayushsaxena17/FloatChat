# Stage 7 - what the owner sets up for login (OIDC provider)

Stage 7's login uses a managed OpenID Connect provider (PRD §15.1, change 5). The API only needs
three public values from it; no secret is involved because the web app is a public client
(Authorization Code with PKCE). This page is the checklist. Everything else in Stage 7 is built
against a local issuer in the dev stack and does not wait for these values.

## Recommended provider: Auth0, free plan

- Standard OIDC: discovery document, RS256 JWKS, `audience` for a custom API, PKCE for SPAs.
- The free plan covers 25,000 monthly active users, password and social login, and basic attack
  protection (checked 2026-10-16; see the sources at the end).
- Clerk was not chosen: its model is session tokens through its own SDK, not a classic
  Authorization Code + PKCE flow against an API audience, so it fights the PRD wording.
- Keycloak was not chosen: it is self-hosted, not managed, and its JVM does not fit next to the
  stack on a 3.7 GB host (an image build already died with ENOMEM on 2026-10-16).

Any other OIDC provider works if it offers discovery, RS256 JWKS, a public SPA client with PKCE
and JWT access tokens with a configurable audience.

## Checklist (about ten minutes)

1. **Create a free Auth0 tenant** at https://auth0.com (region of your choice; the tenant
   domain looks like `your-tenant.eu.auth0.com`).
2. **Create an Application of type "Single Page Application"**, name `FloatChat`. In its
   settings paste these URLs, comma separated, into *Allowed Callback URLs*, *Allowed Logout
   URLs* and *Allowed Web Origins*:

   ```text
   http://localhost:5173, http://127.0.0.1:5173, http://localhost:5174, http://127.0.0.1:5174
   ```

   Every one of the three boxes needs all four entries (type one, press Enter, type the next).
   The app sends its bare origin as the return address, so the entries carry no path. The dev
   stack serves 5173 and the host Vite runs on 5174. Stage 8 adds the staging and production
   domains. Under *Advanced Settings → Grant Types* leave *Authorization Code* and
   *Refresh Token* on; under *Refresh Token Rotation* turn rotation on. Save.
3. **Create an API** (Applications → APIs → Create API), name `FloatChat API`, identifier

   ```text
   https://api.floatchat.app
   ```

   and signing algorithm **RS256**. The identifier is a label, not a URL that must resolve.
   This step is the one people miss: without a registered API and this identifier sent as the
   `audience` on login, Auth0 issues an opaque access token that FastAPI cannot validate as a
   JWT. Allow *Offline Access* on the API (so refresh tokens work for the SPA). Save.
4. **Create two users** (User Management → Users → Create User) in the default
   `Username-Password-Authentication` connection: one that will be the administrator (your own
   email) and one plain researcher for testing. Click the verification mail Auth0 sends when
   the user is created: the bootstrap administrator match needs a verified email. Sign-up
   through the app is also fine once the login page exists.
5. **Hand over the values.** Put these into `~/.local/state/FloatChat/development/.env` (the
   config env the stack reads; not the repository `.env`, which nothing reads):

   ```text
   OIDC_ISSUER=https://your-tenant.eu.auth0.com/
   OIDC_AUDIENCE=https://api.floatchat.app
   OIDC_CLIENT_ID=<the Client ID shown on the FloatChat application page>
   AUTH_BOOTSTRAP_ADMIN_EMAILS=you@example.org
   ```

   The issuer keeps its trailing slash (Auth0 puts it in the `iss` claim). None of these is a
   secret: the client ID and issuer are visible in the browser anyway, which is why they can also
   go into the Stage 7 gate message.

6. **Google sign-in on FloatChat's own page (ADR-0092).** Authentication → Social → Google /
   Gmail (create it if missing). Leave the client ID and secret empty to test with Auth0's
   developer keys; before real users, create a Google Cloud OAuth client (Web application;
   JavaScript origin `https://YOUR-TENANT.auth0.com`, redirect URI
   `https://YOUR-TENANT.auth0.com/login/callback`) and paste its ID and secret here, then publish
   the Google consent screen. Open the connection's **Applications** tab and turn on
   **FloatChat**: without it Auth0 refuses the redirect and the login page shows its error.
   Then add `OIDC_CONNECTION=google-oauth2` to the config env and rerun
   `python3 -m scripts.dev dev`. Optionally turn the Username-Password connection off for
   FloatChat. A Google login is a separate Auth0 user from a password user with the same email.

Nothing else is needed. In particular no Auth0 Action, Rule, Role or custom claim: FloatChat
keeps roles in its own database keyed by the provider subject (ADR-0087), bootstraps the first
administrator from `AUTH_BOOTSTRAP_ADMIN_EMAILS` using the verified email from the provider's
userinfo endpoint, and everyone else starts as `researcher`. Administrators change roles in the
admin screen.

## What happens with the values

- `python3 -m scripts.dev dev` recreates the API container with the new environment. The API
  fetches `OIDC_ISSUER/.well-known/openid-configuration` and the JWKS on first use and validates
  signature, issuer, audience, expiry and the `sub` claim on every request.
- The web app reads `GET /v1/auth/config` at start, so changing the tenant never needs a web
  rebuild (PRD §16.1: rotation does not rebuild the frontend).
- Without the values the dev stack keeps using its local issuer (a Dex container with two test
  users), so the gate check works either way; with them, the same stack logs in through Auth0.

## Sources checked on 2026-10-16

- Auth0 free plan limits: https://www.capterra.com/p/154900/Auth0/pricing/ and
  https://www.costbench.com/software/identity-access-management/auth0/free-plan/ (both list
  25,000 MAU; the two disagree on whether a custom domain needs a card on file, which Stage 8
  will check against https://auth0.com/pricing).
- Opaque versus JWT access tokens and the `audience` parameter:
  https://auth0.com/docs/secure/tokens/access-tokens/get-access-tokens and
  https://auth0.com/docs/get-started/authentication-and-authorization-flow/authorization-code-flow-with-pkce/call-your-api-using-the-authorization-code-flow-with-pkce
