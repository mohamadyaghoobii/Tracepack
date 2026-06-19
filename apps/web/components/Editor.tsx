"use client";

import { useState } from "react";
import type { ExampleItem } from "../lib/api";
import { IconSpark, IconUpload } from "./icons";

const INPUT_TYPES = [
  ["auto", "Auto-detect"],
  ["package_json", "package.json"],
  ["package_lock", "package-lock.json"],
  ["requirements", "requirements.txt"],
  ["pyproject", "pyproject.toml"],
  ["pipfile", "Pipfile"],
  ["env", ".env"],
  ["npmrc", ".npmrc"],
  ["sbom_json", "SBOM (CycloneDX/SPDX)"],
  ["generic", "Generic text"],
] as const;

export function Editor({
  content,
  onContentChange,
  inputType,
  onInputTypeChange,
  projectName,
  onProjectNameChange,
  strictMode,
  onStrictModeChange,
  examples,
  onLoadExample,
  onAnalyze,
  loading,
}: {
  content: string;
  onContentChange: (value: string) => void;
  inputType: string;
  onInputTypeChange: (value: string) => void;
  projectName: string;
  onProjectNameChange: (value: string) => void;
  strictMode: boolean;
  onStrictModeChange: (value: boolean) => void;
  examples: ExampleItem[];
  onLoadExample: (id: string) => void;
  onAnalyze: () => void;
  loading: boolean;
}) {
  const [dragging, setDragging] = useState(false);
  const lineCount = content ? content.split("\n").length : 0;

  function handleDrop(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setDragging(false);
    const file = event.dataTransfer.files?.[0];
    if (!file) return;
    file.text().then(onContentChange);
  }

  return (
    <div className="panel">
      <div className="editor-grid">
        <div className="editor-controls">
          <div className="field">
            <label>Example</label>
            <select defaultValue="" onChange={(e) => e.target.value && onLoadExample(e.target.value)}>
              <option value="">Load a sample…</option>
              {examples.map((ex) => (
                <option key={ex.id} value={ex.id}>{ex.name}</option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Input type</label>
            <select value={inputType} onChange={(e) => onInputTypeChange(e.target.value)}>
              {INPUT_TYPES.map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))}
            </select>
          </div>
          <div className="field grow">
            <label>Project name (optional)</label>
            <input
              type="text"
              value={projectName}
              placeholder="checkout-service"
              onChange={(e) => onProjectNameChange(e.target.value)}
            />
          </div>
          <label className="switch" style={{ paddingBottom: 9 }}>
            <input type="checkbox" checked={strictMode} onChange={(e) => onStrictModeChange(e.target.checked)} />
            Strict mode
          </label>
        </div>

        <div
          className={`dropzone ${dragging ? "drag" : ""}`}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
        >
          <div className="badge-row">
            <span className="tag"><IconUpload className="" /> drag, drop, or paste</span>
          </div>
          <textarea
            value={content}
            spellCheck={false}
            placeholder="Paste package.json, requirements.txt, .env, or an SBOM here…"
            onChange={(e) => onContentChange(e.target.value)}
          />
        </div>

        <div className="editor-foot">
          <span className="meta">{lineCount} lines · {content.length} characters · analysis runs locally against the API</span>
          <button className="btn primary" onClick={onAnalyze} disabled={loading || !content.trim()}>
            {loading ? <span className="spinner" /> : <IconSpark className="" />}
            {loading ? "Analyzing…" : "Run review"}
          </button>
        </div>
      </div>
    </div>
  );
}
