export type Label = "ham" | "spam";
export type Prefs = {
  theme: "light" | "dark";
  language: "en" | "fr";
  history: boolean;
  raw: boolean;
  days: number;
};
export type Prediction = {
  phishing: boolean;
  id: number | null;
  label: Label;
  probability: number;
  model: string;
  ms: number;
  terms: { feature: string; value: number }[];
  indicators: Record<string, number>;
};
export type Entry = Omit<Prediction, "terms" | "indicators" | "id"> & {
  message: string | null;
  length: number;
  created: string;
  id: number;
};
export type Vote = {
  id: number;
  prediction: number;
  label: Label;
  suggested: Label;
  message: string | null;
  created: string;
  reviewed: boolean;
};
export type Page<T> = { total: number; items: T[] };
export type Batch = {
  columns: string[];
  total: number;
  model: string | null;
  rows: {
    row: number;
    phishing: boolean;
    text: string;
    label: Label | null;
    probability: number | null;
    error: string | null;
  }[];
};
export type Trial = {
  name: string;
  kind: string;
  mask: boolean;
  params: Record<string, unknown>;
  f1: number;
  accuracy: number;
  precision: number;
  recall: number;
  std: number;
  folds: number[];
  fit_s: number;
  macro_f1: number;
};
export type Quality = {
  raw: number;
  missing: number;
  duplicates: number;
  conflicts: number;
  clean: number;
  train: Record<Label, number>;
  test: Record<Label, number>;
  checksums: Record<string, string>;
};
export type Dataset = Quality & {
  terms: Record<Label, { name: string; count: number }[]>;
  hist: Record<string, { name: string; ham: number; spam: number }[]>;
};
export type Model = {
  name: string;
  id: string;
  created: string;
  config: { best: Trial; dataset: Quality; sklearn: string; seed: number };
  active: boolean;
  available: boolean;
  metrics: Record<string, number>;
};
export type Summary = {
  recent: Entry[];
  ham: number;
  spam: number;
  activity: { date: string; ham: number; spam: number }[];
};
