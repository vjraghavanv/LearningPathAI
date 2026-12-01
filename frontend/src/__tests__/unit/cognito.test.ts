import { afterEach, describe, expect, it, vi } from "vitest";
import { TOKEN_KEY, completeSignInFromUrl, getIdToken } from "../../auth/cognito";

function fakeJwt(payload: Record<string, unknown>): string {
  const b64 = (o: unknown) => btoa(JSON.stringify(o)).replace(/=+$/, "");
  return `${b64({ alg: "none" })}.${b64(payload)}.sig`;
}

afterEach(() => {
  sessionStorage.clear();
  window.history.replaceState({}, "", "/");
  vi.restoreAllMocks();
});

describe("getIdToken", () => {
  it("returns a token that has not expired", () => {
    const token = fakeJwt({ exp: Math.floor(Date.now() / 1000) + 3600 });
    sessionStorage.setItem(TOKEN_KEY, token);
    expect(getIdToken()).toBe(token);
  });

  it("discards an expired token", () => {
    sessionStorage.setItem(TOKEN_KEY, fakeJwt({ exp: Math.floor(Date.now() / 1000) - 10 }));
    expect(getIdToken()).toBeNull();
    expect(sessionStorage.getItem(TOKEN_KEY)).toBeNull();
  });
});

describe("completeSignInFromUrl", () => {
  it("does nothing without an authorization code", async () => {
    expect(await completeSignInFromUrl()).toBe(false);
  });

  it("rejects a callback whose state does not match (CSRF protection)", async () => {
    sessionStorage.setItem("lp-ai-oauth-state", "expected");
    sessionStorage.setItem("lp-ai-pkce-verifier", "verifier");
    window.history.replaceState({}, "", "/?code=abc&state=forged");
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    await expect(completeSignInFromUrl()).rejects.toThrow(/could not be verified/);
    expect(fetchSpy).not.toHaveBeenCalled();
    expect(window.location.search).toBe("");
  });
});
