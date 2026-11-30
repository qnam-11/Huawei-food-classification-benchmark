"use client";

import Image from "next/image";
import { useLanguage } from "@/i18n/LanguageProvider";
import type { AnalyzeResponse } from "@/types/api";

type Props = {
  result: AnalyzeResponse;
  previewUrl: string | null;
};

export default function ResultCard({ result, previewUrl }: Props) {
  const { t } = useLanguage();
  const prediction = result.prediction;
  const volume = result.volume;
  const nutrition = result.nutrition;
  if (!prediction || !volume || !nutrition) return null;

  const percent = Math.round(prediction.confidence * 100);

  return (
    <section className="rounded-3xl bg-white p-3 shadow-sm ring-1 ring-black/5">
      <div className="flex items-center gap-3">
        <div className="relative h-24 w-24 shrink-0 overflow-hidden rounded-2xl bg-neutral-100">
          {previewUrl ? (
            <Image
              src={previewUrl}
              alt={prediction.name_vi}
              fill
              unoptimized
              sizes="96px"
              className="object-cover"
            />
          ) : null}
        </div>
        <div className="min-w-0 flex-1">
          <h3 className="truncate text-lg font-semibold text-neutral-900">
            {prediction.name_vi}
          </h3>
          <p className="truncate text-sm text-neutral-500">
            {prediction.name_en}
          </p>
          <p className="mt-1 text-xs text-neutral-500">
            {volume.value} {volume.unit} · {t("estimate")} · {percent}%{" "}
            {t("confidence").toLowerCase()}
          </p>
        </div>
        <div className="shrink-0 text-right">
          <p className="text-2xl font-semibold tabular-nums text-neutral-900">
            {nutrition.total.kcal}
          </p>
          <p className="text-xs text-neutral-500">{t("kcal")}</p>
        </div>
      </div>
    </section>
  );
}
