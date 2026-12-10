import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client";
import type { LearnerProfile, MasteryStatus } from "../types/graph";

const STORAGE_KEY = "learngraph_profile_token";

export function useLearner() {
  const [profile, setProfile] = useState<LearnerProfile | null>(null);
  const [loading, setLoading] = useState(true);

  const bootstrap = useCallback(async () => {
    setLoading(true);
    try {
      const urlParams = new URLSearchParams(window.location.search);
      const urlToken = urlParams.get("profile");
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

  const shareUrl = profile
    ? `${window.location.origin}${window.location.pathname}?profile=${profile.share_token}`
    : "";

  return { profile, loading, setMastery, refreshProfile, shareUrl };
}
