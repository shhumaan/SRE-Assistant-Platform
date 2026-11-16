import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Feedback Loop",
};

export default function LearningLayout({ children }: { children: React.ReactNode }) {
  return children;
}
