"use client";

import { useLanguage } from "@/i18n/LanguageProvider";

export default function UnrecognizedNotice({
  message,
}: {
  message: { en: string; vi: string };
}) {
  const { lang } = useLanguage();

  return (
    <section
      role="status"
      className="rounded-3xl border border-amber-200 bg-amber-50 p-5 text-amber-900 shadow-sm"
    >
      <p className="font-medium">{message[lang]}</p>
    </section>
  );
}
