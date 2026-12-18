
import A2UIRenderer from "./a2ui/A2UIRenderer";

import AnalyticsChat from "./components/AnalyticsChat";

import "./App.css";

export default function App() {

  return (

    <div className="application">

      <header className="application-header">

        <h1>Agent for Analytics</h1>

        <p>
          AI-powered conversational analytics
        </p>

      </header>

      <main className="application-layout">

        <aside className="dashboard-panel">

          <h2>Data Overview</h2>

          <A2UIRenderer />

        </aside>

        <section className="conversation-panel">

          <AnalyticsChat />

        </section>

      </main>

    </div>

  );
}
