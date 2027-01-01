import { useUI, Header } from "../ui";
const team = ["[Student 1]", "[Student 2]", "[Student 3]", "[Student 4]"];
export default function About() {
  const { t } = useUI();
  return (
    <>
      <Header
        title={t("About & Methodology", "À propos et méthode")}
        description="SpamGuard AI · Licence Informatique · 2026/2027"
      />
      <section className="panel stack">
        <h2>{t("Objective", "Objectif")}</h2>
        <p>
          {t(
            "Distinguish unwanted English SMS (SPAM) from legitimate messages (HAM) locally. The prediction supports human judgment.",
            "Distinguer localement les SMS anglais indésirables (SPAM) des messages légitimes (HAM). La prédiction aide au jugement humain.",
          )}
        </p>
        <h2>{t("Text processing", "Traitement du texte")}</h2>
        <p>
          {t(
            "Normalize Unicode, tokenize and compare masked and unmasked text. Word counts, TF-IDF word pairs, character fragments and numerical indicators turn text into sparse vectors.",
            "Normalisation Unicode, segmentation et comparaison avec ou sans masquage. Les comptes, paires de mots TF-IDF, fragments de caractères et indices numériques produisent des vecteurs creux.",
          )}
        </p>
        <h2>{t("Experimental protocol", "Protocole expérimental")}</h2>
        <p>
          {t(
            "Remove duplicate texts and label conflicts before a stratified 80/20 split. Compare a majority baseline, Multinomial and Complement Naive Bayes, logistic regression, linear SVM, random forest and decision tree. Rank by mean spam F1 over five folds, breaking ties by precision.",
            "Suppression des doublons et conflits avant séparation stratifiée 80/20. Comparaison de la majorité, Bayes multinomial et complémentaire, régression logistique, SVM linéaire, forêt et arbre de décision. Classement par F1 spam moyen sur cinq plis puis précision.",
          )}
        </p>
        <p>
          {t(
            "Calibrate scores on out-of-fold predictions. Evaluate only the selected pipeline on the held-out test. Precision is the share of alerts that are spam. Recall is the share of spam caught. F1 is their harmonic mean.",
            "Calibration sur scores hors pli. Seul le pipeline retenu passe le test réservé. La précision mesure la part de vrais spams parmi les alertes. Le rappel mesure la part de spams détectés. F1 est leur moyenne harmonique.",
          )}
        </p>
        <h2>{t("Scope and limitations", "Portée et limites")}</h2>
        <p>
          {t(
            "Older English SMS may poorly represent new campaigns. Errors are possible. No email, French or Arabic model has been validated. Interface language does not change the classifier.",
            "Les anciens SMS anglais représentent mal certaines campagnes récentes. Des erreurs restent possibles. Aucun modèle courriel, français ou arabe validé. La langue de l’interface ne change pas le classifieur.",
          )}
        </p>
        <a className="textLink" href="https://doi.org/10.24432/C5CC84">
          Almeida & Hidalgo (2011) · UCI SMS Spam Collection · CC BY 4.0 ↗
        </a>
      </section>
      <section className="panel stack">
        <h2>Université Hassiba Benbouali de Chlef</h2>
        <p>
          {t("Department of Computer Science", "Département d’informatique")} ·
          Licence Informatique · 2026/2027
        </p>
        <p>{team.join(" · ")}</p>
      </section>
    </>
  );
}
