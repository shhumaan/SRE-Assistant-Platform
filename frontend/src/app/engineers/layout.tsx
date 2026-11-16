import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Engineers",
};

export default function EngineersLayout({ children }: { children: React.ReactNode }) {
  return children;
}
