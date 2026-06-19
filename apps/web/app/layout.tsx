import type { Metadata } from "next";
import "./styles.css";

export const metadata: Metadata = {
  title: "Tracepack",
  description: "Secret and dependency inventory review for DevOps teams"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
