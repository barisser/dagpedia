import { useEffect, useRef, useState } from "react";
import { BookOpen, CheckCircle2, Loader2, ShieldCheck, X } from "lucide-react";
import type { AuthConfig, AuthLoginResponse, LearnerProfile } from "../types/graph";

declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (config: {
            client_id: string;
            callback: (response: { credential?: string }) => void;
            auto_select?: boolean;
          }) => void;
          renderButton: (
            parent: HTMLElement,
            options: {
              theme?: "outline" | "filled_blue" | "filled_black";
              size?: "large" | "medium" | "small";
              text?: "signin_with" | "signup_with" | "continue_with" | "signin";
              shape?: "rectangular" | "pill" | "circle" | "square";
              width?: number;
            }
          ) => void;
        };
      };
    };
  }
}

interface AuthModalProps {
  authConfig: AuthConfig;
  profile: LearnerProfile | null;
  onLoginWithGoogle: (credential: string) => Promise<AuthLoginResponse>;
  onClose: () => void;
  onSuccess: (res: AuthLoginResponse) => void;
}

const GSI_SCRIPT_ID = "google-identity-services-script";

function loadGsiScript(): Promise<void> {
  return new Promise((resolve, reject) => {
    if (window.google?.accounts?.id) {
      resolve();
      return;
    }
    const existing = document.getElementById(GSI_SCRIPT_ID) as HTMLScriptElement | null;
    if (existing) {
      existing.addEventListener("load", () => resolve(), { once: true });
      existing.addEventListener("error", () => reject(new Error("Failed to load Google Sign-In")), {
        once: true,
      });
      return;
    }
    const script = document.createElement("script");
    script.id = GSI_SCRIPT_ID;
    script.src = "https://accounts.google.com/gsi/client";
    script.async = true;
    script.defer = true;
    script.onload = () => resolve();
    script.onerror = () => reject(new Error("Failed to load Google Sign-In script"));
    document.head.appendChild(script);
  });
}

export function AuthModal({
  authConfig,
  profile,
  onLoginWithGoogle,
  onClose,
  onSuccess,
}: AuthModalProps) {
  const buttonContainerRef = useRef<HTMLDivElement>(null);
  const [gsiReady, setGsiReady] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loginRef = useRef(onLoginWithGoogle);
  const successRef = useRef(onSuccess);
  loginRef.current = onLoginWithGoogle;
  successRef.current = onSuccess;

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  useEffect(() => {
    if (!authConfig.google_enabled || !authConfig.google_client_id) {
      return;
    }
    let cancelled = false;

    loadGsiScript()
      .then(() => {
        if (cancelled || !window.google?.accounts?.id || !buttonContainerRef.current) return;
        window.google.accounts.id.initialize({
          client_id: authConfig.google_client_id!,
          callback: async (response) => {
            if (!response.credential) {
              setError("Google did not return a valid sign-in credential.");
              return;
            }
            setSubmitting(true);
            setError(null);
            try {
              const res = await loginRef.current(response.credential);
              successRef.current(res);
            } catch (err) {
              setError(err instanceof Error ? err.message : "Sign-in failed.");
            } finally {
              setSubmitting(false);
            }
          },
        });
        buttonContainerRef.current.innerHTML = "";
        window.google.accounts.id.renderButton(buttonContainerRef.current, {
          theme: "outline",
          size: "large",
          text: "continue_with",
          shape: "rectangular",
          width: 320,
        });
        setGsiReady(true);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Unable to load Google Sign-In.");
        }
      });

    return () => {
      cancelled = true;
    };
  }, [authConfig.google_enabled, authConfig.google_client_id]);

  const guestProgressCount =
    (profile?.stats.known ?? 0) + (profile?.stats.familiar ?? 0);

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className="w-full max-w-md rounded border border-neutral-300 bg-white shadow-xl">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-neutral-200 px-5 py-3.5">
          <div className="flex items-center gap-2.5">
            <div className="flex h-7 w-7 items-center justify-center rounded border border-neutral-800 bg-neutral-900 text-white">
              <BookOpen className="h-3.5 w-3.5" />
            </div>
            <div>
              <h2 className="font-wiki-serif text-base font-bold text-neutral-900">
                Sign in to DAGpedia
              </h2>
            </div>
          </div>
          <button
            onClick={onClose}
            className="rounded p-1 text-neutral-500 hover:bg-neutral-100 hover:text-neutral-900"
            aria-label="Close sign in dialog"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Body */}
        <div className="space-y-4 px-5 py-5">
          <p className="text-sm leading-relaxed text-neutral-700">
            Save your mastery states, knowledge frontier, and learning paths to your account so you
            can pick up right where you left off on any device.
          </p>

          {guestProgressCount > 0 && (
            <div className="flex items-start gap-2 rounded border border-emerald-200 bg-emerald-50/70 px-3 py-2.5 text-xs text-emerald-950">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" />
              <span>
                Your current guest progress (
                <strong>{profile?.stats.known ?? 0} known</strong>
                {(profile?.stats.familiar ?? 0) > 0 && (
                  <>
                    , <strong>{profile?.stats.familiar} familiar</strong>
                  </>
                )}
                ) will be automatically saved to your Google account.
              </span>
            </div>
          )}

          {error && (
            <div className="rounded border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-800">
              {error}
            </div>
          )}

          {authConfig.google_enabled && authConfig.google_client_id ? (
            <div className="flex flex-col items-center justify-center py-2">
              {submitting ? (
                <div className="flex items-center gap-2 rounded border border-neutral-300 bg-[#f8f9fa] px-4 py-2.5 text-xs font-medium text-neutral-700">
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Signing you in...
                </div>
              ) : (
                <>
                  <div ref={buttonContainerRef} className="min-h-[44px]" />
                  {!gsiReady && !error && (
                    <div className="flex items-center gap-2 text-xs text-neutral-500">
                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      Loading Google Sign-In...
                    </div>
                  )}
                </>
              )}
            </div>
          ) : (
            <div className="rounded border border-amber-200 bg-amber-50/70 p-3.5 text-xs text-amber-950 space-y-2">
              <div className="font-semibold">Google Sign-In is not configured yet</div>
              <p className="leading-relaxed text-amber-900">
                To enable Google login, create an OAuth 2.0 Web Client ID in Google Cloud Console,
                add <code className="rounded bg-amber-100 px-1 py-0.5">{window.location.origin}</code>{" "}
                under <strong>Authorized JavaScript origins</strong>, and set{" "}
                <code className="rounded bg-amber-100 px-1 py-0.5">GOOGLE_CLIENT_ID</code> in{" "}
                <code className="rounded bg-amber-100 px-1 py-0.5">backend/.env</code>.
              </p>
            </div>
          )}

          <div className="flex items-center gap-1.5 border-t border-neutral-200 pt-3 text-[11px] text-neutral-500">
            <ShieldCheck className="h-3.5 w-3.5 shrink-0 text-neutral-400" />
            <span>
              We only store your Google name, email, and avatar to link your DAGpedia progress.
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
