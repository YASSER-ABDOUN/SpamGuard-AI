import { useEffect, useRef, useState, lazy, Suspense } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Routes,
  Route,
  NavLink,
  Navigate,
  useLocation,
} from "react-router-dom";
import {
  LayoutDashboard,
  ScanText,
  Layers3,
  History,
  FlaskConical,
  Database,
  MessagesSquare,
  Settings2,
  Info,
  PanelLeft,
  ChevronRight,
  Sun,
  Moon,
  Menu,
  ShieldCheck,
  X,
  Languages,
} from "lucide-react";
import { MotionConfig, motion } from "framer-motion";
import "@fontsource-variable/inter";
import "@fontsource/jetbrains-mono/400.css";
import "./style.css";
import shield from "./assets/shield.svg";
import { Context, defaults, Load } from "./ui";
import { api, useData } from "./services";
import type { Prefs, Model } from "./types";
import Dashboard from "./pages/Dashboard";
const Detector = lazy(() => import("./pages/Detector"));
const Batch = lazy(() => import("./pages/Batch"));
const HistoryPage = lazy(() => import("./pages/History"));
const Lab = lazy(() => import("./pages/Lab"));
const Dataset = lazy(() => import("./pages/Dataset"));
const Feedback = lazy(() => import("./pages/Feedback"));
const Settings = lazy(() => import("./pages/Settings"));
const About = lazy(() => import("./pages/About"));
function App() {
  const location = useLocation();
  const settings = useData<Prefs>("settings");
  const models = useData<Model[]>("models");
  const model = models.data?.find((m) => m.active && m.available);
  const prefs = settings.data || defaults;
  const t = (en: string, fr: string) => (prefs.language === "fr" ? fr : en);
  const [mini, collapse] = useState(false),
    [mobile, open] = useState(false),
    [toast, notify] = useState("");
  const dialog = useRef<HTMLDialogElement>(null);
  const resolver = useRef<(s: string) => void>(() => {});
  const admin = () =>
    new Promise<string>((resolve) => {
      resolver.current = resolve;
      dialog.current?.querySelector("form")?.reset();
      dialog.current?.showModal();
    });
  async function run(fn: () => Promise<unknown>) {
    try {
      await fn();
    } catch (e) {
      notify(String(e));
    }
  }
  useEffect(() => {
    if (toast) {
      const id = setTimeout(() => notify(""), 4500);
      return () => clearTimeout(id);
    }
  }, [toast]);
  useEffect(() => {
    document.documentElement.dataset.theme = prefs.theme;
    document.documentElement.lang = prefs.language;
  }, [prefs]);
  useEffect(() => {
    open(false);
    window.scrollTo(0, 0);
  }, [location.pathname]);
  async function save(next: Prefs) {
    const sensitive =
      next.raw !== prefs.raw ||
      next.history !== prefs.history ||
      next.days !== prefs.days;
    const key = sensitive ? await admin() : "";
    if (sensitive && !key) return;
    await api("settings", "PUT", next, key);
    settings.refresh();
    notify(
      next.language === "en" ? "Preferences saved" : "Préférences enregistrées",
    );
  }
  const links = [
    ["/", t("Dashboard", "Tableau de bord"), LayoutDashboard, Dashboard],
    ["/detector", t("Spam Detector", "Détecteur de spam"), ScanText, Detector],
    ["/batch", t("Batch Analysis", "Analyse par lot"), Layers3, Batch],
    ["/history", t("Analysis History", "Historique"), History, HistoryPage],
    ["/laboratory", t("Model Laboratory", "Laboratoire"), FlaskConical, Lab],
    ["/dataset", t("Dataset Explorer", "Jeu de données"), Database, Dataset],
    ["/feedback", t("Feedback Center", "Avis"), MessagesSquare, Feedback],
    ["/settings", t("Settings", "Paramètres"), Settings2, Settings],
    ["/about", t("About & Methodology", "À propos et méthode"), Info, About],
  ] as const;
  const nav = (start: number, end: number) =>
    links.slice(start, end).map(([path, name, Icon]) => (
      <NavLink end key={path} to={path} title={name}>
        <Icon />
        <span>{name}</span>
      </NavLink>
    ));
  return (
    <Context.Provider
      value={{
        t,
        prefs,
        save,
        notify,
        admin,
        run,
        model,
        reload: models.refresh,
      }}
    >
      <div
        className={"layout " + (mini ? "mini " : "") + (mobile ? "mobile" : "")}
      >
        {mobile && (
          <button
            className="scrim"
            onClick={() => open(false)}
            aria-label="Close"
          />
        )}
        <aside>
          <NavLink className="brand" to="/">
            <img src={shield} alt="SpamGuard" />
            <span>
              SpamGuard <b>AI</b>
            </span>
          </NavLink>
          <nav>
            <small>{t("Workspace", "Espace de travail")}</small>
            {nav(0, 4)}
            <small>{t("Intelligence", "Intelligence")}</small>
            {nav(4, 7)}
          </nav>
          <div className="bottom">
            <nav>{nav(7, 9)}</nav>
            <div className="local">
              <ShieldCheck />
              <div>
                <strong>{t("Local processing", "Traitement local")}</strong>
                <p>
                  {t("Data stays on this device", "Données sur cet appareil")}
                </p>
              </div>
            </div>
          </div>
        </aside>
        <div className="workspace">
          <header>
            <div className="row">
              <button
                aria-label="Menu"
                className="plain hamburger"
                onClick={() => open(true)}
              >
                <Menu />
              </button>
              <button
                aria-label="Sidebar"
                className="plain collapseNav"
                onClick={() => collapse(!mini)}
              >
                <PanelLeft />
              </button>
              <span className="crumb">
                {t("Workspace", "Espace de travail")}
                <ChevronRight />
              </span>
              <strong>
                {links.find((r) => r[0] === location.pathname)?.[1]}
              </strong>
            </div>
            <div className="row">
              <span className={"online " + (model ? "ready" : "")}>
                <i />
                {model
                  ? t("Model online", "Modèle actif")
                  : t("Model offline", "Modèle inactif")}
              </span>
              <button
                className="plain"
                aria-label="Language"
                onClick={() =>
                  run(() =>
                    save({
                      ...prefs,
                      language: prefs.language === "en" ? "fr" : "en",
                    }),
                  )
                }
              >
                <Languages />
                {prefs.language.toUpperCase()}
              </button>
              <button
                className="plain"
                aria-label="Theme"
                onClick={() =>
                  run(() =>
                    save({
                      ...prefs,
                      theme: prefs.theme === "light" ? "dark" : "light",
                    }),
                  )
                }
              >
                {prefs.theme === "light" ? <Moon /> : <Sun />}
              </button>
            </div>
          </header>
          <main>
            {settings.error || models.error ? (
              <Load
                error={settings.error || models.error}
                refresh={() => {
                  settings.refresh();
                  models.refresh();
                }}
              />
            ) : !settings.data || !models.data ? (
              <Load refresh={settings.refresh} />
            ) : (
              <Suspense fallback={<div className="panel skeleton" />}>
                <motion.div
                  className="stack"
                  key={location.pathname}
                  initial={{ opacity: 0, y: 4 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.18 }}
                >
                  <Routes>
                    {links.map(([path, , , Page]) => (
                      <Route key={path} path={path} element={<Page />} />
                    ))}
                    <Route path="*" element={<Navigate to="/" />} />
                  </Routes>
                </motion.div>
              </Suspense>
            )}
          </main>
        </div>
      </div>
      {toast && (
        <div className="toast" role="status">
          {toast}
          <button
            className="plain"
            onClick={() => notify("")}
            aria-label="Close"
          >
            <X />
          </button>
        </div>
      )}
      <dialog ref={dialog} onCancel={() => resolver.current("")}>
        <form
          className="stack"
          onSubmit={(e) => {
            e.preventDefault();
            resolver.current(String(new FormData(e.currentTarget).get("key")));
            e.currentTarget.reset();
            dialog.current?.close();
          }}
        >
          <h2>{t("Administrator access", "Accès administrateur")}</h2>
          <p>
            {t(
              "Enter the key from the local project file",
              "Saisissez la clé du fichier local",
            )}{" "}
            <code>.runtime/admin.key</code>
          </p>
          <input
            type="password"
            name="key"
            required
            autoComplete="off"
            aria-label="Key"
          />
          <div className="row">
            <button
              type="button"
              onClick={() => {
                resolver.current("");
                dialog.current?.close();
              }}
            >
              {t("Cancel", "Annuler")}
            </button>
            <button className="primary">{t("Confirm", "Confirmer")}</button>
          </div>
        </form>
      </dialog>
    </Context.Provider>
  );
}
createRoot(document.getElementById("root")!).render(
  <MotionConfig reducedMotion="user">
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </MotionConfig>,
);
