type IconProps = { className?: string };

const base = {
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.7,
  strokeLinecap: "round" as const,
  strokeLinejoin: "round" as const,
  viewBox: "0 0 24 24",
};

export const IconOverview = (p: IconProps) => (
  <svg {...base} {...p}><rect x="3" y="3" width="7" height="9" rx="1.5" /><rect x="14" y="3" width="7" height="5" rx="1.5" /><rect x="14" y="12" width="7" height="9" rx="1.5" /><rect x="3" y="16" width="7" height="5" rx="1.5" /></svg>
);
export const IconAnalyze = (p: IconProps) => (
  <svg {...base} {...p}><path d="M4 7h10M4 12h7M4 17h10" /><circle cx="17.5" cy="15.5" r="3" /><path d="m21 19-1.7-1.7" /></svg>
);
export const IconFindings = (p: IconProps) => (
  <svg {...base} {...p}><path d="M12 3 3 7.5v5c0 5 3.8 7.7 9 8.5 5.2-.8 9-3.5 9-8.5v-5L12 3Z" /><path d="m9 12 2 2 4-4" /></svg>
);
export const IconInventory = (p: IconProps) => (
  <svg {...base} {...p}><path d="M21 8 12 3 3 8l9 5 9-5Z" /><path d="M3 8v8l9 5 9-5V8" /><path d="m7.5 10.5 9 5" /></svg>
);
export const IconRules = (p: IconProps) => (
  <svg {...base} {...p}><path d="M9 4h9a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H9" /><path d="M5 4v16" /><path d="M12 9h4M12 13h4" /></svg>
);
export const IconExamples = (p: IconProps) => (
  <svg {...base} {...p}><rect x="3" y="4" width="18" height="16" rx="2" /><path d="M3 9h18M8 4v5" /></svg>
);
export const IconDocs = (p: IconProps) => (
  <svg {...base} {...p}><path d="M6 3h9l4 4v14a0 0 0 0 1 0 0H6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1Z" /><path d="M14 3v5h5" /></svg>
);
export const IconKey = (p: IconProps) => (
  <svg {...base} {...p}><circle cx="8" cy="15" r="4" /><path d="m11 12 8-8 2 2-2 2 1 1-2 2-1-1-2 2" /></svg>
);
export const IconBox = (p: IconProps) => (
  <svg {...base} {...p}><path d="M21 8 12 3 3 8v8l9 5 9-5V8Z" /><path d="m3 8 9 5 9-5" /><path d="M12 13v8" /></svg>
);
export const IconShield = (p: IconProps) => (
  <svg {...base} {...p}><path d="M12 3 4 6v6c0 4.5 3.2 7.6 8 9 4.8-1.4 8-4.5 8-9V6l-8-3Z" /></svg>
);
export const IconCheck = (p: IconProps) => (
  <svg {...base} {...p}><path d="m5 12 4 4 10-10" /></svg>
);
export const IconCopy = (p: IconProps) => (
  <svg {...base} {...p}><rect x="9" y="9" width="11" height="11" rx="2" /><path d="M5 15V5a2 2 0 0 1 2-2h8" /></svg>
);
export const IconAlert = (p: IconProps) => (
  <svg {...base} {...p}><path d="M12 9v4M12 17h.01" /><path d="M10.3 3.9 2.4 18a1.8 1.8 0 0 0 1.6 2.7h16a1.8 1.8 0 0 0 1.6-2.7L13.7 3.9a1.9 1.9 0 0 0-3.4 0Z" /></svg>
);
export const IconUpload = (p: IconProps) => (
  <svg {...base} {...p}><path d="M12 16V4m0 0L8 8m4-4 4 4" /><path d="M4 16v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2" /></svg>
);
export const IconSpark = (p: IconProps) => (
  <svg {...base} {...p}><path d="M12 3v4M12 17v4M3 12h4M17 12h4" /><path d="m6 6 2.5 2.5M15.5 15.5 18 18M18 6l-2.5 2.5M8.5 15.5 6 18" /></svg>
);
