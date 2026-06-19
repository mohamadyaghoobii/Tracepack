import type { ExampleItem } from "../lib/api";

export function ExamplesView({ examples, onLoad }: { examples: ExampleItem[]; onLoad: (id: string) => void }) {
  return (
    <div className="card-grid">
      {examples.map((ex) => (
        <button className="panel example-card" key={ex.id} onClick={() => onLoad(ex.id)}>
          <div className="panel-title" style={{ marginBottom: 0 }}>
            <span className="rid">{ex.input_type}</span>
            <span className={`intent ${ex.intent}`}>{ex.intent}</span>
          </div>
          <h5>{ex.name}</h5>
          <p>{ex.description}</p>
          <div className="ec-foot">
            <span className="tag">Load into editor →</span>
          </div>
        </button>
      ))}
    </div>
  );
}
