export const en = {
  appTitle: "Meals",
  appSubtitle: "Upload a photo of your meal and see its estimated nutrition.",
  language: "Language",
  today: "Today",
  uploadPrompt: "Drop a photo here or click to browse",
  uploadHint: "JPEG, PNG or WebP, up to {mb} MB",
  changePhoto: "Change photo",
  retry: "Retry",
  analyze: "Analyze",
  analyzing: "Analyzing…",
  confidence: "Confidence",
  volume: "Estimated portion",
  estimate: "estimate",
  total: "This meal",
  per_100g: "Per 100 g",
  per_serving: "Per serving",
  kcal: "Calories",
  protein: "Protein",
  carb: "Carbs",
  fat: "Fat",
  footerNote:
    "Portions and nutrition are estimates from the knowledge base, not a medical measurement.",
  unrecognized:
    "The model cannot recognize the food, please upload another picture.",
  invalid_image: "This file is not a readable image.",
  file_too_large: "The image is larger than {mb} MB.",
  unsupported_type: "Please upload a JPEG, PNG or WebP image.",
  inference_failed: "Something went wrong. Please try again.",
  network_error: "Cannot reach the server. Please try again.",
};

export type Dict = typeof en;
