import { useState, useEffect, useCallback } from "react";
import type { Page } from "./types";
export async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
  key?: string,
): Promise<T> {
  const file = body instanceof File;
  const headers: Record<string, string> = {};
  if (body !== undefined)
    headers["Content-Type"] = file ? "text/csv" : "application/json";
  if (key) headers["X-Admin-Key"] = key;
  const response = await fetch("/api/" + path, {
    method,
    headers,
    body: file ? body : JSON.stringify(body),
  });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw Error(data?.detail || response.statusText);
  }
  return response.json();
}
export function useData<T>(path: string) {
  const [value, set] = useState<{ path: string; data?: T; error?: string }>({
    path: "",
  });
  const [tick, update] = useState(0);
  const refresh = useCallback(() => update((n) => n + 1), []);
  useEffect(() => {
    let current = true;
    if (path)
      api<T>(path)
        .then((data) => {
          if (current) set({ path, data });
        })
        .catch((e) => {
          if (current) set({ path, error: e.message });
        });
    return () => {
      current = false;
    };
  }, [path, tick]);
  return { ...(value.path === path ? value : {}), refresh };
}
export async function all<T>(path: string) {
  const rows: T[] = [];
  for (let number = 1; ; number++) {
    const result = await api<Page<T>>(path + "&size=500&number=" + number);
    rows.push(...result.items);
    if (rows.length >= result.total || !result.items.length) return rows;
  }
}
export function csv(rows: object[]) {
  const escapeCell = (v: unknown) => {
    let s = String(v ?? "");
    if (/^[\s\p{Cc}]*[=+\-@＝＋－＠]|^[\t\r\n]/u.test(s)) s = "'" + s;
    return '"' + s.replaceAll('"', '""') + '"';
  };
  if (!rows.length) throw Error("No rows / Aucune ligne");
  const keys = Object.keys(rows[0]);
  return [keys, ...rows.map((row) => keys.map((k) => Reflect.get(row, k)))]
    .map((line) => line.map(escapeCell).join(","))
    .join("\r\n");
}
export function download(name: string, body: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([body], {
      type: name.endsWith("csv")
        ? "text/csv;charset=utf-8"
        : "application/json",
    }),
  );
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
export const pct = (value: number) => (value * 100).toFixed(2) + "%";
export const date = (value: string, language = document.documentElement.lang) =>
  new Date(value + "Z").toLocaleString(language, {
    dateStyle: "medium",
    timeStyle: "short",
  });
