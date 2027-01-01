import { useState } from "react";
import {
  BarChart,
  Bar,
  Tooltip,
  ResponsiveContainer,
  XAxis,
  YAxis,
} from "recharts";
import {
  Header,
  Load,
  Table,
  Pager,
  Filter,
  Empty,
  Badge,
  useUI,
  featureTitle,
} from "../ui";
import type { Dataset as Data, Page, Label } from "../types";
import { useData } from "../services";
export default function Dataset() {
  const { t, prefs } = useUI();
  const [page, go] = useState(1),
    [label, filter] = useState(""),
    [q, search] = useState(""),
    [term, choose] = useState<Label>("spam"),
    [feature, pick] = useState("length");
  const stats = useData<Data>("dataset/statistics");
  const preview = useData<Page<{ text: string; label: Label }>>(
    "dataset/preview?page=" +
      page +
      "&q=" +
      encodeURIComponent(q) +
      (label ? "&label=" + label : ""),
  );
  const d = stats.data;
  if (!d) return <Load {...stats} />;
  const tooltip = (
    <Tooltip
      contentStyle={{
        background: "var(--card)",
        border: "1px solid var(--line)",
        borderRadius: 10,
      }}
    />
  );
  return (
    <>
      <Header
        title={t("Dataset Explorer", "Jeu de données")}
        description={t(
          "Training split only for charts and previews.",
          "Graphiques et aperçu limités à l’apprentissage.",
        )}
      >
        <a className="textLink" href="https://doi.org/10.24432/C5CC84">
          UCI SMS Spam Collection ↗
        </a>
      </Header>
      <section className="panel stack">
        <h2>{t("Data quality", "Qualité des données")}</h2>
        <div className="stats">
          {[
            [t("Raw rows", "Lignes brutes"), d.raw],
            [t("Missing", "Manquantes"), d.missing],
            [t("Duplicates", "Doublons"), d.duplicates],
            [t("Label conflicts", "Conflits"), d.conflicts],
          ].map(([k, v]) => (
            <div key={k}>
              <p>{k}</p>
              <h2>{v}</h2>
            </div>
          ))}
        </div>
        <p>
          {d.clean} SMS · {t("Training", "Apprentissage")} {d.train.ham} HAM /{" "}
          {d.train.spam} SPAM · Test {d.test.ham} HAM / {d.test.spam} SPAM
        </p>
        <p>Almeida & Hidalgo (2011) · CC BY 4.0</p>
      </section>
      <div className="two">
        <section className="panel stack">
          <h2>
            {t(
              "Distribution by bin upper bound",
              "Distribution par borne supérieure",
            )}
          </h2>
          <select
            aria-label="Feature"
            value={feature}
            onChange={(e) => pick(e.target.value)}
          >
            {Object.keys(d.hist).map((k) => (
              <option key={k} value={k}>
                {featureTitle(k, prefs.language === "fr")}
              </option>
            ))}
          </select>
          <div className="plot">
            <ResponsiveContainer>
              <BarChart data={d.hist[feature]}>
                <XAxis dataKey="name" />
                <YAxis width={38} />
                {tooltip}
                <Bar
                  dataKey="ham"
                  fill="var(--green)"
                  isAnimationActive={false}
                />
                <Bar
                  dataKey="spam"
                  fill="var(--red)"
                  isAnimationActive={false}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="legend row">
            <span>
              <i className="good" />
              HAM
            </span>
            <span>
              <i className="bad" />
              SPAM
            </span>
          </div>
        </section>
        <section className="panel stack">
          <h2>{t("Frequent words", "Mots fréquents")}</h2>
          <select
            aria-label="Words"
            value={term}
            onChange={(e) => choose(e.target.value as Label)}
          >
            <option value="spam">SPAM</option>
            <option value="ham">HAM</option>
          </select>
          <div className="plot">
            <ResponsiveContainer>
              <BarChart data={d.terms[term].slice(0, 10)} layout="vertical">
                <XAxis type="number" />
                <YAxis width={50} type="category" dataKey="name" interval={0} />
                {tooltip}
                <Bar
                  dataKey="count"
                  fill="var(--blue)"
                  isAnimationActive={false}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      </div>
      <section className="panel stack">
        <div className="row">
          <input
            maxLength={100}
            placeholder={t("Search messages", "Rechercher")}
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
        {!preview.data ? (
          <Load {...preview} />
        ) : !preview.data.total ? (
          <Empty />
        ) : (
          <>
            <Table headers={["SMS", t("Label", "Classe")]}>
              {preview.data.items.map((r, i) => (
                <tr key={i}>
                  <td>{r.text}</td>
                  <td>
                    <Badge label={r.label} />
                  </td>
                </tr>
              ))}
            </Table>
            <Pager total={preview.data.total} page={page} set={go} />
          </>
        )}
      </section>
    </>
  );
}
