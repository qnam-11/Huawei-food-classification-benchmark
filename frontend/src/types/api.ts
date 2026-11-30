export type Prediction = {
  class: string;
  name_vi: string;
  name_en: string;
  confidence: number;
};

export type Macros = {
  kcal: number;
  protein_g: number;
  carb_g: number;
  fat_g: number;
};

export type Nutrition = {
  total: Macros;
  per_100g: Macros;
};

export type Volume = {
  value: number;
  unit: "g" | "ml";
  method: "kb_baseline";
  label: "estimate";
};

export type AnalyzeResponse = {
  unknown: boolean;
  prediction?: Prediction | null;
  volume?: Volume | null;
  nutrition?: Nutrition | null;
  kb_verified: boolean;
  message?: { en: string; vi: string } | null;
};
