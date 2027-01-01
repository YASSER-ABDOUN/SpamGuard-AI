import { useEffect, useState } from "react";
import { Play, Check } from "lucide-react";
import { Header, Table, Empty, Load, useUI } from "../ui";
import type { Model, Trial } from "../types";
import { useData, api, date, pct } from "../services";
export default function Lab() {
  const { t, run, admin, model, reload } = useUI();
  const [id, select] = useState(""),
    [chart, pick] = useState("confusion");
  const models = useData<Model[]>("models");
  const status = useData<{ state: string; detail: string }>("training/status");
  const key = id || model?.id || models.data?.[0]?.id;
  const details = useData<Model & { rows: Trial[] }>(
    key ? "models/" + key + "/metrics" : "",
  );
  const report = details.data;
  const busy = status.data?.state === "running";
  const refresh = status.refresh;
  const update = models.refresh;
  useEffect(() => {
    if (!busy) return;
    const timer = setInterval(() => {
      refresh();
      update();
      reload();
    }, 3000);
    return () => clearInterval(timer);
  }, [busy, refresh, update, reload]);
  async function action(train: boolean) {
    const secret = await admin();
    if (!secret) return;
    await api(
      train ? "training/start" : "models/" + key + "/activate",
      "POST",
      undefined,
      secret,
    );
    update();
    details.refresh();
    reload();
    refresh();
  }
  const charts = [
    ["confusion", t("Confusion matrix", "Matrice de confusion")],
    ["roc", "ROC"],
    ["pr", t("Precision–recall", "Précision–rappel")],
    ["calibration", "Calibration"],
    ["importance", t("Importance", "Importance")],
    ["learning", t("Learning curve", "Apprentissage")],
  ];
  const states: Record<string, string> = {
    idle: t("Idle", "En attente"),
    running: t("Training…", "Entraînement…"),
    failed: t("Failed", "Échec"),
    complete: t("Completed", "Terminé"),
  };
  return (
    <>
      <Header
        title={t("Model Laboratory", "Laboratoire de modèles")}
        description={t(
          "Compare five-fold validation results and inspect the final test.",
          "Comparez les cinq plis de validation et examinez le test final.",
        )}
      >
        <button
          className="primary"
          onClick={() => run(() => action(true))}
          disabled={busy}
        >
          <Play />
          {t("Start training", "Entraîner")}
        </button>
      </Header>
      <section className="panel stack">
        {status.error ? (
          <Load {...status} />
        ) : (
          <p>
            {t("Training status", "État")} ·{" "}
            {states[status.data?.state || "idle"]} {status.data?.detail}
          </p>
        )}
        {busy && <progress />}
        {!models.data ? (
          <Load {...models} />
        ) : !key ? (
          <Empty>
            {t("No trained versions yet", "Aucune version entraînée")}
          </Empty>
        ) : (
          <div className="row">
            <select
              aria-label="Version"
              value={key}
              onChange={(e) => select(e.target.value)}
            >
              {models.data.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name} · {date(m.created)} {m.active ? "✓" : ""}
                </option>
              ))}
            </select>
            {report && (
              <button
                disabled={!report.available || report.active}
                onClick={() => run(() => action(false))}
              >
                <Check />
                {report.active
                  ? t("Active", "Actif")
                  : t("Activate", "Activer")}
              </button>
            )}
          </div>
        )}
      </section>
      {key &&
        (!report ? (
          <Load {...details} />
        ) : (
          <>
            <section className="panel stack">
              <div className="row justify-between">
                <h2>
                  {report.name} · {t("Final test", "Test final")}
                </h2>
                <code>{report.id}</code>
              </div>
              <div className="grid3">
                {Object.entries({
                  accuracy: t("Accuracy", "Exactitude"),
                  precision: t("Precision", "Précision"),
                  recall: t("Recall", "Rappel"),
                  f1: "F1 spam",
                  macro_f1: "Macro F1",
                  roc_auc: "ROC-AUC",
                  pr_auc: "PR-AUC",
                  ap: "AP",
                  brier: "Brier",
                }).map(([k, v]) => (
                  <div
                    className="row justify-between border-b border-[var(--line)] pb-2"
                    key={k}
                  >
                    <p>{v}</p>
                    <strong>
                      {k === "brier"
                        ? report.metrics[k].toFixed(4)
                        : pct(report.metrics[k])}
                    </strong>
                  </div>
                ))}
              </div>
              <p>
                TN {report.metrics.tn} · FP {report.metrics.fp} · FN{" "}
                {report.metrics.fn} · TP {report.metrics.tp}
              </p>
              <p>
                {t("Training", "Entraînement")}{" "}
                {report.metrics.training_s.toFixed(1)} s ·{" "}
                {t("Median latency", "Latence médiane")}{" "}
                {report.metrics.latency_ms.toFixed(2)} ms ·{" "}
                {(report.metrics.size_bytes / 1024).toFixed(1)} KiB
              </p>
              <details>
                <summary>
                  {t("Parameters and dataset", "Paramètres et données")}
                </summary>
                <pre>{JSON.stringify(report.config, null, 2)}</pre>
              </details>
            </section>
            <section className="panel">
              <h2>
                {t(
                  "Cross-validation · training split",
                  "Validation croisée · apprentissage",
                )}
              </h2>
              <Table
                headers={[
                  t("Classifier", "Classifieur"),
                  t("Features", "Variables"),
                  "F1 ± σ",
                  t("Precision", "Précision"),
                  t("Recall", "Rappel"),
                  "Macro F1",
                  t("Accuracy", "Exactitude"),
                  t("Parameters", "Paramètres"),
                ]}
              >
                {report.rows.map((r, i) => (
                  <tr key={i}>
                    <td>
                      <details className="border-none p-0">
                        <summary>{r.name}</summary>
                        <code>
                          {r.folds.map(pct).join(" · ")} / {r.fit_s.toFixed(3)}{" "}
                          s
                        </code>
                      </details>
                    </td>
                    <td>
                      {r.kind}
                      {r.mask ? " + mask" : ""}
                    </td>
                    <td className="whitespace-nowrap">
                      {pct(r.f1)} ± {pct(r.std)}
                    </td>
                    <td>{pct(r.precision)}</td>
                    <td>{pct(r.recall)}</td>
                    <td>{pct(r.macro_f1)}</td>
                    <td>{pct(r.accuracy)}</td>
                    <td>
                      <code>{JSON.stringify(r.params)}</code>
                    </td>
                  </tr>
                ))}
              </Table>
            </section>
            <section className="panel stack">
              <select
                value={chart}
                aria-label="Chart"
                onChange={(e) => pick(e.target.value)}
              >
                {charts
                  .filter(
                    ([v]) => report.name !== "Dummy" || v !== "importance",
                  )
                  .map(([v, n]) => (
                    <option key={v} value={v}>
                      {n}
                    </option>
                  ))}
              </select>
              <img
                className="mx-auto max-h-[460px] object-contain"
                alt={chart}
                src={"/api/models/" + key + "/figures/" + chart}
              />
            </section>
          </>
        ))}
    </>
  );
}
