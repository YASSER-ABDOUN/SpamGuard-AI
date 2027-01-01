import { useState } from "react";
import { Trash2, Download, Eye, ThumbsUp, ThumbsDown } from "lucide-react";
import type { Entry, Page } from "../types";
import { useUI, Header, Filter, Badge, Pager, Table, Load, Empty } from "../ui";
import { useData, api, pct, date, all, download, csv } from "../services";
export default function History() {
  const { t, admin, run, notify } = useUI();
  const [page, go] = useState(1),
    [filters, set] = useState<Record<string, string>>({}),
    [item, show] = useState<Entry>();
  const path = "history?" + new URLSearchParams(filters);
  const query = useData<Page<Entry>>(path + "&number=" + page);
  function change(k: string, v: string) {
    const next = { ...filters, [k]: v };
    if (!v) delete next[k];
    set(next);
    go(1);
    show(undefined);
  }
  async function remove(id?: number) {
    if (
      !confirm(
        t(
          "Permanently delete " +
            (id ? "this prediction" : "all history") +
            " and linked feedback?",
          "Supprimer définitivement " +
            (id ? "cette analyse" : "tout l’historique") +
            " et les avis associés ?",
        ),
      )
    )
      return;
    const key = id ? "" : await admin();
    if (!id && !key) return;
    await api(id ? "history/" + id : "history", "DELETE", undefined, key);
    show(undefined);
    go(1);
    query.refresh();
  }
  async function vote(correct: boolean) {
    if (!item) return;
    await api("feedback", "POST", {
      prediction: item.id,
      suggested: correct ? item.label : item.label === "spam" ? "ham" : "spam",
    });
    notify(t("Feedback saved", "Avis enregistré"));
  }
  return (
    <>
      <Header
        title={t("Analysis History", "Historique")}
        description={t(
          "Search covers saved text only. Dates are filtered in UTC.",
          "La recherche porte sur les textes conservés. Filtrage en UTC.",
        )}
      >
        <div className="row">
          <button
            disabled={!query.data?.total}
            onClick={() =>
              run(async () =>
                download("history.csv", csv(await all<Entry>(path))),
              )
            }
          >
            <Download />
            CSV
          </button>
          <button className="danger" onClick={() => run(() => remove())}>
            <Trash2 />
            {t("Clear all", "Tout effacer")}
          </button>
        </div>
      </Header>
      <section className="panel stack">
        <div className="row">
          <input
            type="search"
            placeholder={t("Search stored text", "Rechercher un texte")}
            maxLength={100}
            onChange={(e) => change("q", e.target.value)}
          />
          <Filter value={filters.label || ""} set={(v) => change("label", v)} />
          <label>
            {t("From", "Du")}{" "}
            <input
              type="date"
              max={filters.end}
              onChange={(e) => change("start", e.target.value)}
            />
          </label>
          <label>
            {t("To", "Au")}{" "}
            <input
              type="date"
              min={filters.start}
              onChange={(e) => change("end", e.target.value)}
            />
          </label>
        </div>
        {!query.data ? (
          <Load {...query} />
        ) : !query.data.items.length ? (
          <Empty />
        ) : (
          <>
            <Table
              headers={["SMS", t("Class", "Classe"), "P(spam)", "Date", ""]}
            >
              {query.data.items.map((r) => (
                <tr key={r.id}>
                  <td className="truncate">{r.message || "#" + r.id}</td>
                  <td>
                    <Badge label={r.label} />
                  </td>
                  <td>
                    {r.phishing
                      ? t("Phishing rule", "R\u00e8gle anti-hame\u00e7onnage")
                      : pct(r.probability)}
                  </td>
                  <td>{date(r.created)}</td>
                  <td>
                    <div className="row">
                      <button
                        aria-label={t("Details", "Détails")}
                        onClick={() =>
                          run(async () =>
                            show(await api<Entry>("history/" + r.id)),
                          )
                        }
                      >
                        <Eye />
                      </button>
                      <button
                        className="danger"
                        aria-label={t("Delete", "Supprimer")}
                        onClick={() => run(() => remove(r.id))}
                      >
                        <Trash2 />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </Table>
            <Pager total={query.data.total} set={go} page={page} />
          </>
        )}
      </section>
      {item && (
        <section className="panel stack">
          <div className="row justify-between">
            <h2>SMS #{item.id}</h2>
            <button onClick={() => show(undefined)}>
              {t("Close", "Fermer")}
            </button>
          </div>
          <p className="break-words">
            {item.message || t("Text was not saved.", "Texte non conservé.")}
          </p>
          <div className="row">
            <Badge label={item.label} />
            {item.phishing
              ? t("Phishing rule", "R\u00e8gle anti-hame\u00e7onnage")
              : "P(spam) " + pct(item.probability)}{" "}
            · {item.length} {t("characters", "caractères")} ·{" "}
            {item.ms.toFixed(2)} ms · <code>{item.model}</code>
          </div>
          <div className="row">
            <button onClick={() => run(() => vote(true))}>
              <ThumbsUp />
              Correct
            </button>
            <button onClick={() => run(() => vote(false))}>
              <ThumbsDown />
              Incorrect
            </button>
          </div>
        </section>
      )}
    </>
  );
}
