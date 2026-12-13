
import { useEffect, useState } from "react";
import { MessageProcessor } from "@a2ui/web_core";
import { basicCatalog } from "@a2ui/web_core/catalogs/basic/v1";
import { A2uiSurface, MarkdownContext } from "@a2ui/react";
import { renderMarkdown } from "@a2ui/markdown-it";

const API_URL = import.meta.env.VITE_API_URL;

export default function A2UIRenderer() {
  const [processor] = useState(
    () => new MessageProcessor([basicCatalog])
  );

  const [surfaces, setSurfaces] = useState(
    () => Array.from(processor.model.surfacesMap.values())
  );

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    const sync = () => {
      setSurfaces(
        Array.from(processor.model.surfacesMap.values())
      );
    };

    const createdSub = processor.onSurfaceCreated(sync);
    const deletedSub = processor.onSurfaceDeleted(sync);

    async function loadSurface() {
      try {
        const response = await fetch(
          `${API_URL}/api/a2ui/demo`,
          { signal: controller.signal }
        );

        if (!response.ok) {
          throw new Error("Failed to fetch A2UI messages");
        }

        const messages = await response.json();

        if (controller.signal.aborted) return;

        console.log("A2UI messages:", messages);
        console.log("Registered catalog:", basicCatalog.id);

        processor.processMessages(messages);

        sync();
        setLoading(false);
      } catch (err) {
        if (controller.signal.aborted) return;

        setError(
          err instanceof Error ? err.message : "Unknown error"
        );

        setLoading(false);
      }
    }

    loadSurface();

    return () => {
      controller.abort();
      createdSub.unsubscribe();
      deletedSub.unsubscribe();
    };
  }, [processor]);

  if (loading) {
    return <p>Loading A2UI surface...</p>;
  }

  if (error) {
    return <p style={{ color: "red" }}>{error}</p>;
  }

  
return (
  <MarkdownContext.Provider value={renderMarkdown}>
    <div className="a2ui-container">
      {surfaces.length === 0 && (
        <p>No A2UI surfaces available.</p>
      )}

      {surfaces.map((surface) => (
        <A2uiSurface
          key={surface.id}
          surface={surface}
        />
      ))}
    </div>
  </MarkdownContext.Provider>
);

}
