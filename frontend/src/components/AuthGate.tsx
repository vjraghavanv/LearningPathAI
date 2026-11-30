import { useEffect, useState, type ReactNode } from "react";
import {
  completeSignInFromUrl,
  getIdToken,
  isAuthConfigured,
  signIn,
} from "../auth/cognito";
import "./AuthGate.css";

type State = "checking" | "signed-in" | "signed-out";

/**
 * Shows the app only to signed-in users (Amazon Cognito).
 * Mock-API mode (VITE_MOCK_API=true) and builds without Cognito config skip
 * sign-in, so local development and the GitHub Pages demo keep working.
 */
export function AuthGate({ children }: { children: ReactNode }) {
  const bypass = import.meta.env.VITE_MOCK_API === "true" || !isAuthConfigured();
  const [state, setState] = useState<State>(bypass ? "signed-in" : "checking");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (bypass) return;
    let cancelled = false;
    completeSignInFromUrl()
      .catch((e: Error) => !cancelled && setError(e.message))
      .finally(() => {
        if (!cancelled) setState(getIdToken() ? "signed-in" : "signed-out");
      });
    return () => {
      cancelled = true;
    };
  }, [bypass]);

  if (state === "signed-in") return <>{children}</>;
  if (state === "checking") {
    return (
      <div className="auth-gate" role="status">
        <p className="auth-gate__body">Signing you in…</p>
      </div>
    );
  }
  return (
    <div className="auth-gate">
      <h1 className="auth-gate__title">LearningPath AI</h1>
      <p className="auth-gate__body">
        Sign in to see today&apos;s task, your learning plan and your progress.
      </p>
      {error && (
        <p className="auth-gate__error" role="alert">
          {error}
        </p>
      )}
      <button className="auth-gate__button" onClick={() => void signIn()}>
        Sign in or create an account
      </button>
    </div>
  );
}
