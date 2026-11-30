"use client";

import { useEffect, useRef, useState } from "react";
import Dashboard from "@/components/Dashboard";
import ErrorBanner from "@/components/ErrorBanner";
import ImageUploader from "@/components/ImageUploader";
import LanguageToggle from "@/components/LanguageToggle";
import ResultCard from "@/components/ResultCard";
import UnrecognizedNotice from "@/components/UnrecognizedNotice";
import { useLanguage } from "@/i18n/LanguageProvider";
import { ApiError, analyze } from "@/lib/api";
import type { AnalyzeResponse } from "@/types/api";

const MAX_UPLOAD_MB = 10;

export default function Home() {
  const { t } = useLanguage();
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  function handleSelect(next: File) {
    setResult(null);
    setError(null);
    setFile(next);
    setPreviewUrl(URL.createObjectURL(next));
  }

  function handleReset() {
    setFile(null);
    setResult(null);
    setError(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
  }

  async function handleAnalyze() {
    if (!file) return;
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      setResult(await analyze(file, controller.signal));
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") return;
      setError(err instanceof ApiError ? err.code : "inference_failed");
    } finally {
      if (abortRef.current === controller) setLoading(false);
    }
  }

  const showUpload = !result || result.unknown;

  return (
    <main className="mx-auto min-h-screen w-full max-w-xl px-4 py-8">
      <header className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-4xl font-semibold tracking-tight text-neutral-900">
            {t("appTitle")}
          </h1>
          <p className="mt-1 text-sm text-neutral-500">{t("appSubtitle")}</p>
        </div>
        <LanguageToggle />
      </header>

      <section className="mt-6 space-y-4">
        {showUpload ? (
          <>
            <ImageUploader
              previewUrl={previewUrl}
              maxUploadMb={MAX_UPLOAD_MB}
              disabled={loading}
              onSelect={handleSelect}
              onError={(code) => {
                setResult(null);
                setError(code);
              }}
            />

            <button
              type="button"
              onClick={handleAnalyze}
              disabled={!file || loading}
              className="w-full rounded-2xl bg-[#8d1d3b] px-4 py-3 text-base font-medium text-white transition-colors hover:bg-[#741730] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#8d1d3b] disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? t("analyzing") : t("analyze")}
            </button>
          </>
        ) : null}

        {error ? <ErrorBanner code={error} maxUploadMb={MAX_UPLOAD_MB} /> : null}

        {result?.unknown && result.message ? (
          <UnrecognizedNotice message={result.message} />
        ) : null}

        {result && !result.unknown && result.nutrition && result.volume ? (
          <>
            <ResultCard result={result} previewUrl={previewUrl} />
            <Dashboard nutrition={result.nutrition} volume={result.volume} />
            <button
              type="button"
              onClick={handleReset}
              className="w-full rounded-2xl border border-neutral-300 bg-white px-4 py-2.5 text-sm font-medium text-neutral-700 hover:bg-neutral-50"
            >
              {t("changePhoto")}
            </button>
          </>
        ) : null}
      </section>

      <footer className="mt-10 text-xs text-neutral-500">
        {t("footerNote")}
      </footer>
    </main>
  );
}
