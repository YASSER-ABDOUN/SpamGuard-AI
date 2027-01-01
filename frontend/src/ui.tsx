import { createContext, useContext, type ReactNode } from "react";
import { ArrowLeft, ArrowRight, Inbox, RefreshCw } from "lucide-react";
import type { Label, Prefs, Model } from "./types";
export const defaults: Prefs = {
  language: "en",
  theme: "light",
  history: true,
  raw: false,
  days: 30,
};
export const Context = createContext<{
  t: (en: string, fr: string) => string;
  prefs: Prefs;
  save: (next: Prefs) => Promise<void>;
  notify: (msg: string) => void;
  admin: () => Promise<string>;
  run: (fn: () => Promise<unknown>) => Promise<void>;
  model?: Model;
  reload: () => void;
}>({
  t: (en) => en,
  prefs: defaults,
  save: async () => {},
  notify: () => {},
  admin: async () => "",
  run: async (f) => {
    await f();
  },
  reload: () => {},
});
export const useUI = () => useContext(Context);
export function Header({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children?: ReactNode;
}) {
  return (
    <div className="heading">
      <div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
      {children}
    </div>
  );
}
export function Load({
  error,
  refresh,
}: {
  error?: string;
  refresh: () => void;
}) {
  const { t } = useUI();
  return error ? (
    <div className="panel warning" role="alert">
      {error}{" "}
      <button onClick={refresh}>
        <RefreshCw />
        {t("Retry", "Réessayer")}
      </button>
    </div>
  ) : (
    <div aria-busy="true" className="panel skeleton" />
  );
}
export function Empty({ children }: { children?: ReactNode }) {
  const { t } = useUI();
  return (
    <div className="empty">
      <Inbox />
      {children || t("No results", "Aucun résultat")}
    </div>
  );
}
export function Badge({ label }: { label: Label }) {
  return (
    <span className={"badge " + label}>
      <i />
      {label.toUpperCase()}
    </span>
  );
}
export function Pager({
  total,
  page,
  set,
}: {
  total: number;
  page: number;
  set: (n: number) => void;
}) {
  const max = Math.max(1, Math.ceil(total / 10));
  return (
    <div className="row justify-end">
      <button
        aria-label="Previous"
        disabled={page <= 1}
        onClick={() => set(page - 1)}
      >
        <ArrowLeft />
      </button>
      {page} / {max}
      <button
        aria-label="Next"
        disabled={page >= max}
        onClick={() => set(page + 1)}
      >
        <ArrowRight />
      </button>
    </div>
  );
}
export function Filter({
  value,
  set,
}: {
  value: string;
  set: (v: string) => void;
}) {
  const { t } = useUI();
  return (
    <select
      aria-label={t("Classification", "Classe")}
      value={value}
      onChange={(e) => set(e.target.value)}
    >
      <option value="">{t("All classes", "Toutes les classes")}</option>
      <option value="ham">HAM</option>
      <option value="spam">SPAM</option>
    </select>
  );
}
export function Table({
  headers,
  children,
}: {
  headers: string[];
  children: ReactNode;
}) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            {headers.map((v, i) => (
              <th key={i}>{v}</th>
            ))}
          </tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  );
}
export function featureTitle(key: string, fr: boolean) {
  const names: Record<string, string[]> = {
    length: ["Length", "Longueur"],
    words: ["Words", "Mots"],
    digits: ["Digits", "Chiffres"],
    urls: ["URLs", "URL"],
    uppercase: ["Uppercase ratio", "Taux de majuscules"],
    exclamations: ["Exclamations", "Exclamations"],
    currency: ["Currency symbols", "Devises"],
    special: ["Special character ratio", "Taux de caractères spéciaux"],
    numbers: ["Numbers", "Nombres"],
  };
  return names[key]?.[Number(fr)] || key;
}
