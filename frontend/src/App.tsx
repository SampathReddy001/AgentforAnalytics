
import A2UIRenderer from "./a2ui/A2UIRenderer";
import "./App.css";

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>Agent for Analytics</h1>
        <p>AI-powered conversational analytics using A2UI</p>
      </header>

      <main className="app-content">
        <A2UIRenderer />
      </main>
    </div>
  );
}

export default App;
