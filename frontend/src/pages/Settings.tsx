import { useState, useEffect } from "react";
import { defaults, useUI, Header } from "../ui";
import type { Prefs } from "../types";
export default function Settings() {
  const { t, prefs, save, run, model } = useUI();
  const [draft, set] = useState(prefs);
  useEffect(() => set(prefs), [prefs]);
  return (
    <>
      <Header
        title={t("Settings", "Paramètres")}
        description={t(
          "Preferences apply to this local installation.",
          "Préférences de cette installation locale.",
        )}
      />
      <form
        className="panel stack"
        onSubmit={(e) => {
          e.preventDefault();
          run(() => save(draft));
        }}
      >
        <h2>{t("Appearance", "Apparence")}</h2>
        <div className="row justify-between">
          <label htmlFor="theme">{t("Theme", "Thème")}</label>
          <select
            id="theme"
            value={draft.theme}
            onChange={(e) =>
              set({ ...draft, theme: e.target.value as Prefs["theme"] })
            }
          >
            <option value="light">{t("Light", "Clair")}</option>
            <option value="dark">{t("Dark", "Sombre")}</option>
          </select>
        </div>
        <div className="row justify-between">
          <label htmlFor="lang">
            {t("Interface language", "Langue de l’interface")}
          </label>
          <select
            id="lang"
            value={draft.language}
            onChange={(e) =>
              set({ ...draft, language: e.target.value as Prefs["language"] })
            }
          >
            <option value="en">English</option>
            <option value="fr">Français</option>
          </select>
        </div>
        <h2>{t("Privacy & retention", "Confidentialité et conservation")}</h2>
        <p>
          {t(
            "History keeps date, class, spam estimate, model version, message length and processing time. Text storage is optional. Disabling storage affects future analyses. Clear existing records in History.",
            "L’historique conserve date, classe, estimation, version du modèle, longueur et durée. Le texte est facultatif. La désactivation concerne les analyses futures. Effacez les données existantes dans l’historique.",
          )}
        </p>
        <label className="row">
          <input
            type="checkbox"
            checked={draft.history}
            onChange={(e) =>
              set({ ...draft, history: e.target.checked, raw: false })
            }
          />
          {t("Keep prediction history", "Conserver l’historique")}
        </label>
        <label className="row">
          <input
            type="checkbox"
            disabled={!draft.history}
            checked={draft.raw}
            onChange={(e) => set({ ...draft, raw: e.target.checked })}
          />
          {t(
            "Store original SMS text in SQLite",
            "Conserver les SMS dans SQLite",
          )}
        </label>
        <label className="row">
          {t("Delete records older than (days)", "Supprimer après (jours)")}
          <input
            type="number"
            min="1"
            required
            max="3650"
            value={draft.days || ""}
            onChange={(e) => set({ ...draft, days: +e.target.value })}
          />
        </label>
        <p>
          {t(
            "Shortening retention immediately deletes expired records and linked feedback.",
            "Une durée plus courte supprime immédiatement les analyses expirées et leurs avis.",
          )}
        </p>
        <div className="row">
          <button className="primary">
            {t("Save preferences", "Enregistrer")}
          </button>
          <button type="button" onClick={() => set(defaults)}>
            {t("Restore defaults", "Valeurs par défaut")}
          </button>
        </div>
      </form>
      <section className="panel">
        <h2>{t("Active model", "Modèle actif")}</h2>
        <p>
          {model?.name || "—"} · {model?.id} · SMS EN
        </p>
      </section>
    </>
  );
}
