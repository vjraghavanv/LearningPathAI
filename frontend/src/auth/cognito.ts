/**
 * Amazon Cognito sign-in using the managed login page with the OAuth 2.0
 * authorization-code flow + PKCE (Well-Architected SEC02-BP04, finding F01).
 *
 * - The app never sees the user's password: Cognito's hosted page does.
 * - PKCE protects the code exchange in a public (secret-less) browser client.
 * - The ID token is kept in sessionStorage (cleared when the tab closes) and
 *   sent as `Authorization: Bearer <id_token>`; API Gateway's Cognito
 *   authorizer verifies its signature, issuer, audience and expiry.
 *
 * Configuration comes from build-time env vars written from the CDK outputs:
 *   VITE_COGNITO_DOMAIN     e.g. https://learningpath-ai-123456789012.auth.us-east-1.amazoncognito.com
 *   VITE_COGNITO_CLIENT_ID  the user pool app client id
 *   VITE_REDIRECT_URI       optional; defaults to the app origin + "/"
 */

export const TOKEN_KEY = "lp-ai-token";
const VERIFIER_KEY = "lp-ai-pkce-verifier";
const STATE_KEY = "lp-ai-oauth-state";

const DOMAIN = (import.meta.env.VITE_COGNITO_DOMAIN ?? "").replace(/\/$/, "");
const CLIENT_ID = import.meta.env.VITE_COGNITO_CLIENT_ID ?? "";

export function isAuthConfigured(): boolean {
  return Boolean(DOMAIN && CLIENT_ID);
}

function redirectUri(): string {
  return import.meta.env.VITE_REDIRECT_URI ?? `${window.location.origin}/`;
}

function base64Url(bytes: Uint8Array): string {
  let s = "";
  bytes.forEach((b) => (s += String.fromCharCode(b)));
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function randomString(bytes = 32): string {
  const a = new Uint8Array(bytes);
  crypto.getRandomValues(a);
  return base64Url(a);
}

async function sha256(text: string): Promise<string> {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return base64Url(new Uint8Array(digest));
}

/** Decode a JWT payload (no verification — API Gateway verifies). */
function jwtPayload(token: string): Record<string, unknown> | null {
  try {
    const part = token.split(".")[1];
    const json = atob(part.replace(/-/g, "+").replace(/_/g, "/"));
    return JSON.parse(json);
  } catch {
    return null;
  }
}

/** The stored ID token if present and not expired (30 s skew), else null. */
export function getIdToken(): string | null {
  const token = sessionStorage.getItem(TOKEN_KEY);
  if (!token) return null;
  const exp = Number(jwtPayload(token)?.exp ?? 0);
  if (!exp || exp * 1000 < Date.now() + 30_000) {
    sessionStorage.removeItem(TOKEN_KEY);
    return null;
  }
  return token;
}

/** The signed-in user's email (display only). */
export function currentUserEmail(): string | null {
  const token = getIdToken();
  const email = token ? jwtPayload(token)?.email : null;
  return typeof email === "string" ? email : null;
}

/** Redirect the browser to the Cognito managed sign-in page. */
export async function signIn(): Promise<void> {
  const verifier = randomString(48);
  const state = randomString(16);
  sessionStorage.setItem(VERIFIER_KEY, verifier);
  sessionStorage.setItem(STATE_KEY, state);
  const params = new URLSearchParams({
    response_type: "code",
    client_id: CLIENT_ID,
    redirect_uri: redirectUri(),
    scope: "openid email",
    state,
    code_challenge_method: "S256",
    code_challenge: await sha256(verifier),
  });
  window.location.assign(`${DOMAIN}/oauth2/authorize?${params.toString()}`);
}

/**
 * If the current URL carries an authorization code, exchange it for tokens.
 * Returns true when a sign-in was completed.
 */
export async function completeSignInFromUrl(): Promise<boolean> {
  const url = new URL(window.location.href);
  const code = url.searchParams.get("code");
  if (!code) return false;

  const state = url.searchParams.get("state");
  const expectedState = sessionStorage.getItem(STATE_KEY);
  const verifier = sessionStorage.getItem(VERIFIER_KEY);
  sessionStorage.removeItem(STATE_KEY);
  sessionStorage.removeItem(VERIFIER_KEY);
  // Clean the code out of the address bar either way
  window.history.replaceState({}, document.title, url.pathname);

  if (!verifier || !state || state !== expectedState) {
    throw new Error("Sign-in could not be verified. Please try again.");
  }

  const response = await fetch(`${DOMAIN}/oauth2/token`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      grant_type: "authorization_code",
      client_id: CLIENT_ID,
      code,
      redirect_uri: redirectUri(),
      code_verifier: verifier,
    }).toString(),
  });
  if (!response.ok) {
    throw new Error("Sign-in failed. Please try again.");
  }
  const tokens = (await response.json()) as { id_token?: string };
  if (!tokens.id_token) throw new Error("Sign-in failed. Please try again.");
  sessionStorage.setItem(TOKEN_KEY, tokens.id_token);
  return true;
}

/** Clear the local session and end the Cognito session. */
export function signOut(): void {
  sessionStorage.removeItem(TOKEN_KEY);
  const params = new URLSearchParams({ client_id: CLIENT_ID, logout_uri: redirectUri() });
  window.location.assign(`${DOMAIN}/logout?${params.toString()}`);
}
