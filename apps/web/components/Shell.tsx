export function Shell({ children }: { children: React.ReactNode }) {
  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="logo">T</div>
          <div>
            <strong>Tracepack</strong>
            <span>Secrets + SBOM</span>
          </div>
        </div>
        <nav>
          <a href="#analyze">Analyze</a>
          <a href="#inventory">Inventory</a>
          <a href="#findings">Findings</a>
          <a href="#roadmap">Roadmap</a>
        </nav>
      </aside>
      <section className="content">{children}</section>
    </main>
  );
}
