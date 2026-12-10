import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import { initAnalytics } from "../lib/analytics";
import type {
  AuthConfig,
  AuthLoginResponse,
  AuthUser,
  LearnerProfile,
  MasteryStatus,
} from "../types/graph";

const STORAGE_KEY = "learngraph_profile_token";

export function useLearner() {
  const [profile, setProfile] = useState<LearnerProfile | null>(null);
  const [user, setUser] = useState<AuthUser | null>(null);
  const [authConfig, setAuthConfig] = useState<AuthConfig>({
    google_enabled: false,
    google_client_id: null,
  });
  const [loading, setLoading] = useState(true);

  const bootstrap = useCallback(async () => {
    setLoading(true);
    try {
      const [configRes, sessionRes] = await Promise.all([
        api.getAuthConfig().catch(
          (): AuthConfig => ({
            google_enabled: false,
            google_client_id: null,
            ga_measurement_id: null,
          })
        ),
        api.getAuthMe().catch(() => ({
          authenticated: false,
          user: null,
          profile: null,
        })),
      ]);

      setAuthConfig(configRes);
      if (configRes.ga_measurement_id) {
        initAnalytics(configRes.ga_measurement_id);
      }

      const urlParams = new URLSearchParams(window.location.search);
      const urlToken = urlParams.get("profile");

      if (sessionRes.authenticated && sessionRes.user && sessionRes.profile) {
        setUser(sessionRes.user);
        if (!urlToken || urlToken === sessionRes.profile.share_token) {
          localStorage.setItem(STORAGE_KEY, sessionRes.profile.share_token);
          setProfile(sessionRes.profile);
          return;
        }
      } else {
        setUser(null);
      }

      const savedToken = urlToken || localStorage.getItem(STORAGE_KEY);

      if (savedToken) {
        try {
          const existing = await api.getLearner(savedToken);
          localStorage.setItem(STORAGE_KEY, existing.share_token);
          setProfile(existing);
          return;
        } catch {
          // Token not found (e.g. fresh DB); fall through to create a new profile
        }
      }

      const created = await api.createLearner("Explorer");
      localStorage.setItem(STORAGE_KEY, created.share_token);
      setProfile(created);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void bootstrap();
  }, [bootstrap]);

  const setMastery = useCallback(
    async (
      conceptId: string,
      status: MasteryStatus,
      options?: { cascadePrerequisites?: boolean; source?: "self" | "inferred" | "diagnostic" }
    ) => {
      if (!profile) return null;
      const updated = await api.updateMastery(profile.share_token, [
        {
          concept_id: conceptId,
          status,
          cascade_prerequisites: options?.cascadePrerequisites ?? false,
          source: options?.source ?? "self",
        },
      ]);
      setProfile(updated);
      return updated;
    },
    [profile]
  );

  const refreshProfile = useCallback(async () => {
    if (!profile) return;
    const fresh = await api.getLearner(profile.share_token);
    setProfile(fresh);
  }, [profile]);

  const loginWithGoogle = useCallback(
    async (credential: string): Promise<AuthLoginResponse> => {
      const guestToken = !user && profile ? profile.share_token : null;
      const res = await api.loginWithGoogle(credential, guestToken);
      setUser(res.user);
      setProfile(res.profile);
      localStorage.setItem(STORAGE_KEY, res.profile.share_token);

      // Clear ?profile= query param if it pointed to an old guest profile
      const url = new URL(window.location.href);
      if (url.searchParams.has("profile")) {
        url.searchParams.delete("profile");
        window.history.replaceState(null, "", `${url.pathname}${url.search}`);
      }
      return res;
    },
    [profile, user]
  );

  const logout = useCallback(async () => {
    await api.logout();
    setUser(null);
    localStorage.removeItem(STORAGE_KEY);
    const created = await api.createLearner("Explorer");
    localStorage.setItem(STORAGE_KEY, created.share_token);
    setProfile(created);
  }, []);

  const shareUrl = profile
    ? `${window.location.origin}${window.location.pathname}?profile=${profile.share_token}`
    : "";

  return {
    profile,
    user,
    authConfig,
    loading,
    setMastery,
    refreshProfile,
    loginWithGoogle,
    logout,
    shareUrl,
  };
}
