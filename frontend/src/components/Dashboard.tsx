"use client";

import { useLanguage } from "@/i18n/LanguageProvider";
import type { Macros, Nutrition } from "@/types/api";

const ROWS: { key: keyof Macros; label: "protein" | "carb" | "fat"; dot: string }[] = [
  { key: "protein_g", label: "protein", dot: "bg-[#a51c3c]" },
  { key: "carb_g", label: "carb", dot: "bg-[#e8a3b4]" },
  { key: "fat_g", label: "fat", dot: "bg-[#6b6b6b]" },
];

export default function Dashboard({
  nutrition,
  volume,
}: {
  nutrition: Nutrition;
  volume: { value: number; unit: string };
}) {
  const { t } = useLanguage();
  const { total, per_100g: per100 } = nutrition;
  const max = Math.max(total.protein_g, total.carb_g, total.fat_g, 0.0001);

  return (
    <div className="space-y-4">
      <section className="rounded-3xl bg-white p-5 shadow-sm ring-1 ring-black/5">
        <div className="flex items-baseline justify-between gap-3">
          <h2 className="text-xl font-semibold text-neutral-900">{t("today")}</h2>
          <p className="text-sm text-neutral-500">
            <span className="text-2xl font-semibold text-neutral-900 tabular-nums">
              {total.kcal}
            </span>{" "}
            {t("kcal")}
          </p>
        </div>

        <div className="mt-4 space-y-3">
          {ROWS.map((row) => {
            const value = total[row.key];
            return (
              <div key={row.key}>
                <div className="flex items-center justify-between text-sm">
                  <span className="flex items-center gap-2 text-neutral-700">
                    <span className={`h-2.5 w-2.5 rounded-full ${row.dot}`} />
                    {t(row.label)}
                  </span>
                  <span className="tabular-nums text-neutral-900">
                    {value.toFixed(1)} g
                  </span>
                </div>
                <div className="mt-1.5 h-2 rounded-full bg-neutral-200">
                  <div
                    className={`h-2 rounded-full ${row.dot}`}
                    style={{ width: `${(value / max) * 100}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>

        <p className="mt-4 text-xs text-neutral-500">
          {t("volume")}: {volume.value} {volume.unit}
        </p>
      </section>

      <section className="rounded-3xl bg-white p-5 shadow-sm ring-1 ring-black/5">
        <h2 className="text-lg font-semibold text-neutral-900">
          {t("per_100g")} / {t("per_serving")}
        </h2>
        <table className="mt-3 w-full text-sm">
          <thead>
            <tr className="text-left text-xs uppercase tracking-wide text-neutral-500">
              <th className="pb-2 font-medium" />
              <th className="pb-2 text-right font-medium">{t("per_100g")}</th>
              <th className="pb-2 text-right font-medium">{t("per_serving")}</th>
            </tr>
          </thead>
          <tbody>
            {(["kcal", "protein_g", "carb_g", "fat_g"] as const).map((key) => (
              <tr key={key} className="border-t border-neutral-100">
                <th className="py-2.5 text-left font-medium text-neutral-700">
                  {t(
                    key === "kcal"
                      ? "kcal"
                      : key === "protein_g"
                        ? "protein"
                        : key === "carb_g"
                          ? "carb"
                          : "fat",
                  )}
                </th>
                <td className="py-2.5 text-right tabular-nums text-neutral-900">
                  {key === "kcal" ? per100[key] : per100[key].toFixed(1)}
                </td>
                <td className="py-2.5 text-right tabular-nums text-neutral-900">
                  {key === "kcal" ? total[key] : total[key].toFixed(1)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
