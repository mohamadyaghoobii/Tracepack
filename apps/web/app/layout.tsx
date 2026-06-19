import type { Metadata } from "next";
import "./styles.css";

export const metadata: Metadata = {
  title: "Tracepack — Secret & dependency review",
  description: "Review secrets, SBOMs, and dependency inventories before they reach CI/CD or production.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
