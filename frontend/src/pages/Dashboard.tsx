import { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  ArrowUpRight,
  CalendarDays,
  Cpu,
  MessagesSquare,
  Plus,
  ShieldAlert,
  ShieldCheck,
  Percent,
  ChartNoAxesCombined,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
} from "recharts";
import { Badge, Empty, Header, Load, Table, useUI } from "../ui";
import type { Summary } from "../types";
import { useData, pct, date } from "../services";

function Wave() {
  return (
    <svg
      className="wave"
      viewBox="0 0 640 170"
      preserveAspectRatio="none"
      aria-hidden
    >
      {Array.from({ length: 35 }, (_, i) => (
        <path
          key={i}
          fill="none"
          stroke="currentColor"
          strokeOpacity={0.58 - i * 0.009}
          strokeWidth="1.1"
          d={
            "M-20 " +
            (120 + i * 2) +
            " Q120 " +
            (190 - i * 5) +
            " 240 " +
            (95 + i * 2) +
            " T465 " +
            (75 - i * 2) +
            " T680 " +
            (50 + i * 4)
          }
        />
      ))}
    </svg>
  );
}
export default function Dashboard() {
  const { t, model, prefs } = useUI();
  const [days, setDays] = useState(7);
  const query = useData<Summary>("dashboard/statistics?days=" + days);
  const data = query.data;
  const ham = t("Legitimate", "Légitimes");
  const action = t("Analyze message", "Analyser un SMS");
  if (!data) return <Load {...query} />;
  const total = data.ham + data.spam;
  const stats = [
    [t("Total analyzed", "Total analysé"), total, MessagesSquare, "blue"],
    [t("Spam detected", "Spams détectés"), data.spam, ShieldAlert, "red"],
    [ham, data.ham, ShieldCheck, "green"],
    [
      t("Spam rate", "Taux de spam"),
      total ? ((data.spam * 100) / total).toFixed(1) + "%" : "—",
      Percent,
      "purple",
    ],
  ] as const;
  const chart = data.activity.map((d) => ({
    ...d,
    date: new Date(d.date + "T12:00:00Z").toLocaleDateString(prefs.language, {
      day: "numeric",
      month: "short",
      timeZone: "UTC",
    }),
  }));
  return (
    <>
      <Header
        title={t("Dashboard", "Tableau de bord")}
        description={t(
          "Monitor your SMS activity and model performance.",
          "Suivez vos analyses de SMS et les performances du modèle.",
        )}
      >
        <Link className="button primary" to="/detector">
          <Plus />
          {action}
        </Link>
      </Header>
      <div className="stats">
        {stats.map(([name, n, Icon, color]) => (
          <section key={name} className="panel stat">
            <div className={"tile " + color}>
              <Icon />
            </div>
            <div>
              <p>{name}</p>
              <strong>{n.toLocaleString(prefs.language)}</strong>
            </div>
          </section>
        ))}
      </div>
      <Link to="/laboratory" className="banner">
        <Wave />
        <div className="row identity">
          <span className="chip">
            <Cpu />
          </span>
          <div>
            <div className="eyebrow">
              <i />
              {model
                ? t("Active model", "Modèle actif")
                : t("Model offline", "Modèle inactif")}
            </div>
            <h2>{model?.name || t("Train a model", "Entraîner un modèle")}</h2>
          </div>
        </div>
        {model && (
          <div className="performance">
            {[
              ["accuracy", t("Accuracy", "Exactitude")],
              ["precision", t("Precision", "Précision")],
              ["f1", "F1-score"],
            ].map(([key, name]) => (
              <div key={key}>
                <span>{name}</span>
                <strong>{pct(model.metrics[key])}</strong>
              </div>
            ))}
          </div>
        )}
        <span className="jump">
          <ArrowUpRight />
        </span>
      </Link>
      <div className="charts">
        <section className="panel activity">
          <div className="row justify-between">
            <h2>{t("Analysis activity", "Activité")}</h2>
            <label className="period">
              <CalendarDays />
              <select
                aria-label="Period"
                value={days}
                onChange={(e) => setDays(+e.target.value)}
              >
                {[7, 14, 30, 90].map((n) => (
                  <option key={n} value={n}>
                    {t("Last " + n + " days", n + " derniers jours")}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <div className="row legend">
            <span>
              <i className="good" />
              {ham}
            </span>
            <span>
              <i className="bad" />
              Spam
            </span>
          </div>
          <div className="plot">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={chart}
                margin={{ top: 8, right: 14, left: -20, bottom: 0 }}
              >
                <CartesianGrid
                  stroke="var(--line)"
                  strokeDasharray="4 4"
                  vertical={false}
                />
                <XAxis
                  dataKey="date"
                  axisLine={false}
                  tickLine={false}
                  minTickGap={18}
                  tickMargin={9}
                />
                <YAxis
                  axisLine={false}
                  tickLine={false}
                  allowDecimals={false}
                  domain={[0, (v: number) => v || 4]}
                />
                <Tooltip
                  contentStyle={{
                    background: "var(--card)",
                    border: "1px solid var(--line)",
                    borderRadius: 10,
                  }}
                />
                <Area
                  dataKey="ham"
                  name={ham}
                  type="monotone"
                  stroke="var(--green)"
                  strokeWidth={2.5}
                  fill="var(--green)"
                  fillOpacity={0.11}
                  isAnimationActive={false}
                />
                <Area
                  dataKey="spam"
                  name="Spam"
                  type="monotone"
                  stroke="var(--red)"
                  strokeWidth={2.5}
                  fill="var(--red)"
                  fillOpacity={0.1}
                  isAnimationActive={false}
                />
              </AreaChart>
            </ResponsiveContainer>
            {!chart.some((d) => d.ham + d.spam) && (
              <div className="noactivity">
                <ChartNoAxesCombined />
                {t(
                  "No analyses in this period",
                  "Aucune analyse sur cette période",
                )}
              </div>
            )}
          </div>
        </section>
        <section className="panel">
          <h2>{t("Classification distribution", "Répartition des classes")}</h2>
          <div className="distributionRing">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  stroke="none"
                  innerRadius="73%"
                  outerRadius="94%"
                  dataKey="value"
                  startAngle={90}
                  endAngle={-270}
                  data={
                    total
                      ? [
                          { value: data.ham, fill: "var(--green)" },
                          { value: data.spam, fill: "var(--red)" },
                        ]
                      : [{ value: 1, fill: "var(--track)" }]
                  }
                  isAnimationActive={false}
                />
              </PieChart>
            </ResponsiveContainer>
            <div>
              <strong>{total}</strong>
              <p>{t("Messages", "Messages")}</p>
            </div>
          </div>
          {(
            [
              ["ham", ham, "good"],
              ["spam", "Spam", "bad"],
            ] as const
          ).map(([key, name, color]) => (
            <div className="legend split" key={key}>
              <span>
                <i className={color} />
                {name}
              </span>
              <b>{data[key]}</b>
              <span>
                {total ? ((data[key] * 100) / total).toFixed(1) + "%" : "—"}
              </span>
            </div>
          ))}
        </section>
      </div>
      <section className="panel recent">
        <div className="row justify-between">
          <h2>{t("Recent analyses", "Analyses récentes")}</h2>
          <Link className="textLink" to="/history">
            {t("View history", "Historique")}
            <ArrowRight />
          </Link>
        </div>
        {!total ? (
          <Empty>
            {prefs.history
              ? t(
                  "Analyze your first message to see it here.",
                  "Analysez votre premier message pour le voir ici.",
                )
              : t("History is disabled.", "Historique désactivé.")}
          </Empty>
        ) : (
          <Table
            headers={[
              "Message",
              t("Classification", "Classe"),
              t("Spam probability", "Probabilité de spam"),
              "Date",
            ]}
          >
            {data.recent.map((r) => (
              <tr key={r.id}>
                <td className="truncate">{r.message || "SMS #" + r.id}</td>
                <td>
                  <Badge label={r.label} />
                </td>
                <td>
                  {r.phishing
                    ? t("Phishing rule", "R\u00e8gle anti-hame\u00e7onnage")
                    : pct(r.probability)}
                </td>
                <td>{date(r.created, prefs.language)}</td>
              </tr>
            ))}
          </Table>
        )}
      </section>
    </>
  );
}
