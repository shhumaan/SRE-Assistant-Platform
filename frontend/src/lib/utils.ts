import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

/** Join class names and resolve Tailwind conflicts (later classes win). */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

// ─── Display helpers ─────────────────────────────────────────────────────────
// Colour classes use Tailwind's own palette (red/orange/yellow/green stay as
// signal colours). Neutral and brand colours come from the theme tokens.

/** "pending_approval" -> "Pending Approval" */
export function formatStatusText(value: string | null | undefined): string {
  if (!value) return "";
  return value
    .split("_")
    .filter(Boolean)
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}

/** Absolute date and time in the viewer's locale. */
export function formatDate(value: string | Date | null | undefined): string {
  if (!value) return "-";
  const d = value instanceof Date ? value : new Date(value);
  if (Number.isNaN(d.getTime())) return "-";
  return d.toLocaleString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

/** "5m ago", "3h ago", "2d ago". Falls back to a date after 30 days. */
export function formatRelativeTime(value: string | Date | null | undefined): string {
  if (!value) return "-";
  const d = value instanceof Date ? value : new Date(value);
  if (Number.isNaN(d.getTime())) return "-";
  const seconds = Math.round((Date.now() - d.getTime()) / 1000);
  if (seconds < 0) return "just now";
  if (seconds < 60) return "just now";
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 30) return `${days}d ago`;
  return formatDate(d);
}

/** 0.83 -> "83%". Accepts 0-1 values. */
export function formatConfidence(score: number | null | undefined): string {
  if (score === null || score === undefined || Number.isNaN(score)) return "-";
  return `${Math.round(score * 100)}%`;
}

export function getSeverityColor(severity: string | null | undefined): string {
  switch (severity) {
    case "critical":
      return "bg-red-100 text-red-800 border-red-300";
    case "high":
      return "bg-orange-100 text-orange-800 border-orange-300";
    case "medium":
      return "bg-yellow-100 text-yellow-800 border-yellow-300";
    case "low":
      return "bg-green-100 text-green-800 border-green-300";
    default:
      return "bg-muted text-muted-foreground border-border";
  }
}

export function getStatusColor(status: string | null | undefined): string {
  switch (status) {
    case "detected":
      return "bg-red-100 text-red-800";
    case "analyzing":
      return "bg-indigo-100 text-indigo-800";
    case "pending_approval":
      return "bg-yellow-100 text-yellow-800";
    case "approved":
      return "bg-teal-100 text-teal-800";
    case "executing":
      return "bg-orange-100 text-orange-800";
    case "resolved":
      return "bg-green-100 text-green-800";
    case "failed":
      return "bg-red-100 text-red-800";
    case "escalated":
      return "bg-orange-100 text-orange-800";
    default:
      return "bg-muted text-muted-foreground";
  }
}

export function getRiskColor(risk: string | null | undefined): string {
  switch (risk) {
    case "critical":
      return "bg-red-100 text-red-800 border-red-300";
    case "high":
      return "bg-orange-100 text-orange-800 border-orange-300";
    case "medium":
      return "bg-yellow-100 text-yellow-800 border-yellow-300";
    case "low":
      return "bg-green-100 text-green-800 border-green-300";
    default:
      return "bg-muted text-muted-foreground border-border";
  }
}

export function getActionStatusColor(status: string | null | undefined): string {
  switch (status) {
    case "proposed":
      return "bg-muted text-muted-foreground";
    case "pending_approval":
      return "bg-yellow-100 text-yellow-800";
    case "approved":
      return "bg-teal-100 text-teal-800";
    case "rejected":
      return "bg-red-100 text-red-800";
    case "executing":
      return "bg-orange-100 text-orange-800";
    case "succeeded":
      return "bg-green-100 text-green-800";
    case "failed":
      return "bg-red-100 text-red-800";
    case "rolled_back":
      return "bg-orange-100 text-orange-800";
    default:
      return "bg-muted text-muted-foreground";
  }
}
