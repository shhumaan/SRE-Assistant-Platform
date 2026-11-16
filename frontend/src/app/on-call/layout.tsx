import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "On-Call",
};

export default function OnCallLayout({ children }: { children: React.ReactNode }) {
  return children;
}
