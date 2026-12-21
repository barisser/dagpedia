declare global {
  interface Window {
    dataLayer?: unknown[];
    gtag?: (...args: unknown[]) => void;
    __DAGPEDIA_GA_ID?: string;
  }
}

let initializedMeasurementId: string | null =
  typeof window !== "undefined" ? window.__DAGPEDIA_GA_ID || null : null;

/**
 * Idempotently loads Google Analytics 4 (gtag.js) for the given Measurement ID (e.g. G-XXXXXXXXXX).
 * Safe to call multiple times or with an empty/null ID (no-op in local dev).
 */
export function initAnalytics(measurementId?: string | null): void {
  const id = (measurementId || "").trim();
  if (!id || initializedMeasurementId === id) {
    return;
  }
  initializedMeasurementId = id;

  window.dataLayer = window.dataLayer || [];
  if (!window.gtag) {
    window.gtag = function gtag(...args: unknown[]) {
      window.dataLayer!.push(args);
    };
  }

  window.gtag("js", new Date());
  window.gtag("config", id, {
    send_page_view: true,
  });

  const scriptId = "dagpedia-ga4-script";
  if (!document.getElementById(scriptId)) {
    const script = document.createElement("script");
    script.id = scriptId;
    script.async = true;
    script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(id)}`;
    document.head.appendChild(script);
  }
}

export function trackPageView(path: string, title?: string): void {
  if (!initializedMeasurementId || !window.gtag) return;
  window.gtag("event", "page_view", {
    page_path: path,
    page_title: title || document.title,
  });
}

export function trackEvent(
  eventName: string,
  params?: Record<string, string | number | boolean>
): void {
  if (!initializedMeasurementId || !window.gtag) return;
  window.gtag("event", eventName, params || {});
}
