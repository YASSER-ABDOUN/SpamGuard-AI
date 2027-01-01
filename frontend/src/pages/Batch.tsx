import { useState } from "react";
import { FileUp, Download } from "lucide-react";
import { useUI, Header, Table, Badge, Filter, Pager, Empty } from "../ui";
import { api, pct, csv, download, useData } from "../services";
import type { Batch as Data } from "../types";

export default function Batch() {
  const { model, t, run } = useUI();
  const [file, set] = useState<File>(),
    [data, show] = useState<Data>(),
    [column, choose] = useState("");
  const [q, search] = useState(""),
    [label, filter] = useState(""),
    [busy, wait] = useState(false),
    [page, go] = useState(1);
  const limits = useData<{ max_bytes: number; max_rows: number }>("health");
  async function upload(next?: File, col?: string) {
    if (!next || busy) return;
    wait(true);
    go(1);
    search("");
    filter("");
    if (!col) {
      set(undefined);
      show(undefined);
    }
    try {
      if (
        !next.name.toLowerCase().endsWith(".csv") ||
        !next.size ||
        (limits.data && next.size > limits.data.max_bytes)
      )
        throw Error(
          t(
            "Select a non-empty CSV within the limit.",
            "Choisissez un CSV non vide dans la limite.",
          ),
        );
      const response = await api<Data>(
        "predict/batch" + (col ? "?column=" + encodeURIComponent(col) : ""),
        "POST",
        next,
      );
      set(next);
      show(response);
      choose(col || response.columns[0]);
    } finally {
      wait(false);
    }
  }
  const rows = data?.rows || [];
  const filtered = rows.filter(
    (r) =>
      (!label || label === r.label) &&
      r.text.toLowerCase().includes(q.toLowerCase()),
  );
  return (
    <>
      <Header
        title={t("Batch Analysis", "Analyse par lot")}
        description={t(
          "Classify a column of English SMS messages.",
          "Analysez une colonne de SMS en anglais.",
        )}
      />
      <section className="panel stack">
        <label
          className="drop"
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => {
            e.preventDefault();
            run(() => upload(e.dataTransfer.files[0]));
          }}
        >
          <FileUp />
          <h2>
            {file?.name ||
              t(
                "Drop a CSV here or browse",
                "Déposez un CSV ou cliquez pour choisir",
              )}
          </h2>
          <span>
            UTF-8 · {t("comma-separated", "séparateur virgule")} ·{" "}
            {limits.data?.max_rows} {t("rows", "lignes")} ·{" "}
            {limits.data?.max_bytes} octets
          </span>
          <input
            type="file"
            accept=".csv"
            disabled={busy}
            onChange={(e) => {
              const f = e.target.files?.[0];
              e.target.value = "";
              run(() => upload(f));
            }}
          />
        </label>
        {data && (
          <div className="row">
            <label>
              {t("Message column", "Colonne des SMS")}{" "}
              <select
                value={column}
                disabled={busy}
                onChange={(e) => {
                  choose(e.target.value);
                  show({ ...data, rows: [] });
                }}
              >
                {data.columns.map((c) => (
                  <option key={c}>{c}</option>
                ))}
              </select>
            </label>
            <button
              className="primary"
              disabled={!model || busy}
              onClick={() => run(() => upload(file, column))}
            >
              {t("Analyze", "Analyser")} ({data.total})
            </button>
          </div>
        )}
        {busy && <progress aria-label="Processing" />}
      </section>
      {rows.length > 0 && (
        <section className="panel stack">
          <div className="row justify-between">
            <h2>
              HAM {rows.filter((r) => r.label === "ham").length} · SPAM{" "}
              {rows.filter((r) => r.label === "spam").length} ·{" "}
              {t("Invalid", "Invalides")} {rows.filter((r) => r.error).length}
            </h2>
            <button
              onClick={() =>
                download(
                  "batch.csv",
                  csv(rows.map((r) => ({ ...r, model: data?.model }))),
                )
              }
            >
              <Download />
              CSV
            </button>
          </div>
          <div className="row">
            <input
              placeholder={t("Search", "Rechercher")}
              value={q}
              onChange={(e) => {
                search(e.target.value);
                go(1);
              }}
            />
            <Filter
              value={label}
              set={(v) => {
                filter(v);
                go(1);
              }}
            />
          </div>
          {filtered.length ? (
            <Table headers={["#", "SMS", t("Class", "Classe"), "P(spam)"]}>
              {filtered.slice((page - 1) * 10, page * 10).map((r) => (
                <tr key={r.row}>
                  <td>{r.row}</td>
                  <td>{r.text}</td>
                  <td>
                    {r.label ? (
                      <Badge label={r.label} />
                    ) : (
                      t("Invalid row", "Ligne invalide")
                    )}
                  </td>
                  <td>
                    {r.probability === null
                      ? "—"
                      : r.phishing
                        ? t("Phishing rule", "R\u00e8gle anti-hame\u00e7onnage")
                        : pct(r.probability)}
                  </td>
                </tr>
              ))}
            </Table>
          ) : (
            <Empty />
          )}
          <Pager page={page} set={go} total={filtered.length} />
        </section>
      )}
    </>
  );
}
