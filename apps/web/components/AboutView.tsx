export function AboutView() {
  return (
    <div className="panel">
      <div className="prose">
        <p>
          <strong>Tracepack</strong> reviews dependency files, environment files, package manifests, and
          lightweight SBOMs before they reach CI/CD or production. It is the secrets, SBOM, and dependency
          inventory module of a larger DevOps and DevSecOps platform, and runs as a standalone tool.
        </p>

        <h3>What it detects</h3>
        <ul>
          <li>Secret-like values: API keys, tokens, JWTs, AWS keys, private keys, GitHub and Slack tokens, registry tokens, and credentials inside connection strings.</li>
          <li>Dependency hygiene: floating versions, broad ranges, unpinned requirements, and missing lockfile signals.</li>
          <li>Supply chain risk: remote code execution in scripts, install lifecycle hooks, unpinned git/URL dependencies, and insecure HTTP sources.</li>
          <li>SBOM and metadata: CycloneDX/SPDX inventory, components missing versions, and missing license metadata.</li>
        </ul>

        <h3>How scoring works</h3>
        <p>
          Every analysis starts at 100. Each issue subtracts <code>severity weight × confidence</code> points
          (critical 32, high 18, medium 9, low 3, info 0), and the floor is 0. The grade band (A–F) and a full
          point-by-point breakdown are returned with every result.
        </p>

        <h3>Secret redaction</h3>
        <p>
          Findings only ever contain redacted evidence — the middle of every secret is masked and credentials
          inside URLs are replaced with <code>****</code>. Full values are never echoed back, and nothing is sent
          to an AI provider unless one is explicitly configured.
        </p>

        <h3>AI assistance</h3>
        <p>
          AI is optional and disabled by default (<code>AI_PROVIDER=none</code>). The deterministic analyzer is
          fully functional on its own. When enabled, only redacted findings are passed to the provider.
        </p>

        <h3>OpsDeck integration</h3>
        <p>
          Every analysis is a stable JSON document (<code>schema_version</code>, findings, inventory, and scoring)
          designed to be ingested as an OpsDeck run without transformation.
        </p>
      </div>
    </div>
  );
}
