import { useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ScanText,
  Copy,
  Download,
  ThumbsUp,
  ThumbsDown,
  ShieldCheck,
  MessageSquare,
} from "lucide-react";
import { useUI, Badge, Header, Empty, featureTitle } from "../ui";
import { api, pct, download } from "../services";
import type { Prediction } from "../types";

export default function Detector() {
  const { model, t, prefs, notify, run } = useUI();
  const [text, set] = useState(""),
    [busy, wait] = useState(false);
  const [result, show] = useState<Prediction>();
  function change(v: string) {
    show(undefined);
    set(v);
  }
  async function analyze() {
    wait(true);
    try {
      show(await api<Prediction>("predict", "POST", { text }));
    } finally {
      wait(false);
    }
  }
  async function vote(correct: boolean) {
    if (!result) return;
    await api("feedback", "POST", {
      prediction: result.id,
      suggested: correct
        ? result.label
        : result.label === "spam"
          ? "ham"
          : "spam",
    });
    notify(t("Feedback saved", "Avis enregistré"));
  }
  const examples = [
    "Hey, are we still meeting at the library after class?",
    "Congratulations! You won a £1000 cash prize. Call 08001234567 NOW to claim your free reward!",
  ];
  return (
    <>
      <Header
        title={t("Spam Detector", "Détecteur de spam")}
        description={t(
          "Check one English SMS using the active local model.",
          "Vérifiez un SMS en anglais avec le modèle local actif.",
        )}
      />
      {!model && (
        <Link to="/laboratory" className="panel textLink">
          {t(
            "No model available. Open Model Laboratory.",
            "Aucun modèle disponible. Ouvrir le laboratoire.",
          )}
        </Link>
      )}
      <div className="two items-start">
        <form
          className="panel stack"
          onSubmit={(e) => {
            e.preventDefault();
            if (text.trim()) run(analyze);
          }}
        >
          <div className="row">
            <MessageSquare />
            <select
              aria-label={t("Message type", "Type de message")}
              defaultValue="sms"
            >
              <option value="sms">SMS</option>
              <option value="email" disabled>
                {t("Email (unavailable)", "Courriel (indisponible)")}
              </option>
            </select>
          </div>
          <label className="stack">
            {t("Message content", "Contenu du message")}
            <textarea
              className="text-base text-[var(--text)]"
              disabled={busy}
              placeholder={t(
                "Paste or type an English SMS…",
                "Collez ou saisissez un SMS en anglais…",
              )}
              required
              maxLength={5000}
              value={text}
              onChange={(e) => change(e.target.value)}
            />
          </label>
          <div className="row justify-between muted text-xs">
            <span>
              {text.length} / 5000 {t("characters", "caractères")} ·{" "}
              {text.match(/\S+/g)?.length || 0} {t("words", "mots")}
            </span>
            <button
              className="plain"
              type="button"
              disabled={busy || !text}
              onClick={() => change("")}
            >
              {t("Clear", "Effacer")}
            </button>
          </div>
          <div className="row">
            <span className="muted">
              {t("Try an example", "Essayer un exemple")}
            </span>
            {examples.map((v, i) => (
              <button
                key={i}
                type="button"
                disabled={busy}
                onClick={() => change(v)}
              >
                SMS {i + 1}
              </button>
            ))}
          </div>
          <button className="primary" disabled={!text.trim() || !model || busy}>
            <ScanText />
            {busy
              ? t("Analyzing…", "Analyse en cours…")
              : t("Analyze message", "Analyser le message")}
          </button>
          <p className="text-xs">
            {!prefs.history
              ? t("History disabled.", "Historique désactivé.")
              : prefs.raw
                ? t(
                    "History includes your message text.",
                    "Le texte est conservé dans l’historique.",
                  )
                : t(
                    "History stores metadata only. Your message text is discarded.",
                    "Seules les métadonnées sont conservées. Le texte est écarté.",
                  )}
          </p>
        </form>
        <section className="panel stack" aria-live="polite">
          <h2>{t("Analysis result", "Résultat")}</h2>
          {!result ? (
            <Empty>
              <ShieldCheck />
              {t(
                "Analyze a message to see its classification.",
                "Analysez un message pour voir son classement.",
              )}
            </Empty>
          ) : (
            <motion.div
              className="stack"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
            >
              <div className="row justify-between">
                <Badge label={result.label} />
                <code>{result.ms.toFixed(2)} ms</code>
              </div>
              {result.phishing ? (
                <section role="alert" className="stack">
                  <h2 className="danger">
                    {t("Possible phishing", "Hame\u00e7onnage probable")}
                  </h2>
                  <p>
                    {t(
                      "This message asks for sensitive details. Do not reply with card numbers, passwords or verification codes. The safety rule flagged this request as spam.",
                      "Ce message demande des informations sensibles. Ne communiquez aucun num\u00e9ro de carte, mot de passe ou code. La r\u00e8gle de protection a signal\u00e9 ce message comme spam.",
                    )}
                  </p>
                  <small>
                    {t(
                      "Model estimate before the safety rule",
                      "Estimation du mod\u00e8le avant la r\u00e8gle",
                    )}{" "}
                    : {pct(result.probability)}
                  </small>
                </section>
              ) : (
                <div>
                  <h1>{pct(result.probability)}</h1>
                  <p>
                    {t(
                      "Estimated spam probability. The classifier uses its own decision boundary.",
                      "Probabilité estimée de spam. Le classifieur utilise sa propre frontière de décision.",
                    )}
                  </p>
                  <progress
                    className={"probability " + result.label}
                    aria-label="P(spam)"
                    value={result.probability}
                    max={1}
                  />
                </div>
              )}
              <details open={!result.phishing}>
                <summary>
                  {result.phishing
                    ? t(
                        "Original model contributions",
                        "Contributions du mod\u00e8le initial",
                      )
                    : t(
                        "What influenced the decision?",
                        "Pourquoi cette décision ?",
                      )}
                </summary>
                {result.terms.length ? (
                  <>
                    <p className="text-xs">
                      {t(
                        "Signed contributions to the model score. Positive values favor spam.",
                        "Contributions au score. Les valeurs positives favorisent le spam.",
                      )}
                    </p>
                    {[true, false].map((spam) => (
                      <div className="row my-3" key={String(spam)}>
                        {result.terms.some((r) => r.value > 0 === spam) && (
                          <strong className="w-full text-xs">
                            {spam
                              ? t("Toward spam", "En faveur de SPAM")
                              : t("Toward legitimate", "En faveur de HAM")}
                          </strong>
                        )}
                        {result.terms
                          .filter((r) => (spam ? r.value > 0 : r.value < 0))
                          .map((r) => (
                            <mark
                              className={
                                "rounded-md bg-[var(--bg)] px-2 py-1 " +
                                (spam ? "spam" : "ham")
                              }
                              key={r.feature}
                            >
                              <code>
                                {r.feature.replace("__", " · ")}{" "}
                                {spam ? "+" : ""}
                                {r.value.toPrecision(3)}
                              </code>
                            </mark>
                          ))}
                      </div>
                    ))}
                  </>
                ) : (
                  <p>
                    {t(
                      "No local contributions available.",
                      "Contributions locales indisponibles.",
                    )}
                  </p>
                )}
              </details>
              <details>
                <summary>
                  {t("Message indicators", "Indicateurs du message")}
                </summary>
                {Object.entries(result.indicators).map(([k, v]) => (
                  <div key={k} className="row justify-between">
                    {featureTitle(k, prefs.language === "fr")}
                    <code>
                      {["uppercase", "special"].includes(k) ? pct(v) : v}
                    </code>
                  </div>
                ))}
              </details>
              <div className="row">
                <button
                  onClick={() =>
                    run(async () => {
                      await navigator.clipboard.writeText(
                        JSON.stringify(result, null, 2),
                      );
                      notify(t("Copied", "Copié"));
                    })
                  }
                >
                  <Copy />
                  {t("Copy", "Copier")}
                </button>
                <button
                  onClick={() =>
                    download("prediction.json", JSON.stringify(result, null, 2))
                  }
                >
                  <Download />
                  JSON
                </button>
              </div>
              {result.id ? (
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
              ) : (
                <p>
                  {t(
                    "Feedback requires prediction history.",
                    "Activez l’historique pour envoyer un avis.",
                  )}
                </p>
              )}
            </motion.div>
          )}
        </section>
      </div>
    </>
  );
}
