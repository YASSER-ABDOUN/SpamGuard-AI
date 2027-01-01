import { useState } from "react";
import { Download, Check } from "lucide-react";
import type { Page, Vote } from "../types";
import { Header, Pager, Table, Load, Empty, Badge, useUI } from "../ui";
import { api, useData, download, all, csv, date } from "../services";
export default function Feedback() {
  const { t, run, admin } = useUI();
  const [page, go] = useState(1);
  const query = useData<Page<Vote>>("feedback?number=" + page);
  async function review(id: number) {
    const key = await admin();
    if (!key) return;
    await api("feedback/" + id, "PUT", undefined, key);
    query.refresh();
  }
  return (
    <>
      <Header
        title={t("Feedback Center", "Avis")}
        description={t(
          "Review suggested labels. Feedback is never added to training automatically.",
          "Vérifiez les classes proposées. Aucun ajout automatique à l’entraînement.",
        )}
      >
        <button
          disabled={!query.data?.total}
          onClick={() =>
            run(async () =>
              download(
                "reviewed.csv",
                csv(await all<Vote>("feedback?reviewed=true")),
              ),
            )
          }
        >
          <Download />
          {t("Export reviewed", "Exporter les avis vérifiés")}
        </button>
      </Header>
      <section className="panel">
        {!query.data ? (
          <Load {...query} />
        ) : !query.data.total ? (
          <Empty>
            {t(
              "Mark a prediction correct or incorrect to add feedback.",
              "Marquez une prédiction correcte ou incorrecte.",
            )}
          </Empty>
        ) : (
          <>
            <Table
              headers={[
                "SMS",
                t("Prediction", "Prédiction"),
                t("Suggestion", "Suggestion"),
                "Date",
                t("Review", "Validation"),
              ]}
            >
              {query.data.items.map((r) => (
                <tr key={r.id}>
                  <td>{r.message || "#" + r.prediction}</td>
                  <td>
                    <Badge label={r.label} />
                  </td>
                  <td>
                    <Badge label={r.suggested} />
                  </td>
                  <td>{date(r.created)}</td>
                  <td>
                    {r.reviewed ? (
                      <Check className="green" />
                    ) : (
                      <button onClick={() => run(() => review(r.id))}>
                        {t("Mark reviewed", "Valider")}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </Table>
            <Pager total={query.data.total} set={go} page={page} />
          </>
        )}
      </section>
    </>
  );
}
