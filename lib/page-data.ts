import { BarChart3, Building2, Camera, ClipboardList, Map, Navigation, Settings, UserRound } from "lucide-react";

export const navigation = [
  { href: "/overview", label: "Overview", icon: BarChart3 },
  { href: "/explore", label: "Explore map", icon: Map },
  { href: "/route-planner", label: "Route planner", icon: Navigation },
  { href: "/scanner", label: "AI sidewalk scanner", icon: Camera },
  { href: "/reports", label: "Community reports", icon: ClipboardList },
  { href: "/places", label: "Accessible places", icon: Building2 },
  { href: "/civic", label: "Civic dashboard", icon: BarChart3 },
  { href: "/activity", label: "My activity", icon: UserRound },
  { href: "/settings", label: "Settings", icon: Settings },
];

export const pages: Record<string, { title: string; description: string; requirement: string }> = {
  "/explore": { title: "Explore accessibility data", description: "Inspect pedestrian segments, barriers, and the freshness of mapped information.", requirement: "A PostGIS-backed map import is required before coverage can be shown." },
  "/route-planner": { title: "Plan an accessible route", description: "Find routes shaped by your mobility requirements—not just distance.", requirement: "Routing becomes available after the pedestrian network and mobility profiles are configured." },
  "/scanner": { title: "AI sidewalk scanner", description: "Submit an image for an evaluated model to identify supported visible infrastructure conditions.", requirement: "Image analysis is unavailable until the Phase 5 model pipeline is installed and evaluated." },
  "/reports": { title: "Community reports", description: "Report barriers, review their status, and help keep local data current.", requirement: "Report submission opens after secure authentication and persistent storage are enabled." },
  "/places": { title: "Accessible places", description: "Find destinations with preserved accessibility information and provenance.", requirement: "Place records and source integrations are not configured yet." },
  "/civic": { title: "Civic dashboard", description: "Understand local accessibility conditions from verified records and transparent metrics.", requirement: "Civic analytics requires an authorized account and database-backed records." },
  "/activity": { title: "My activity", description: "Track your reports, saved routes, and contribution history.", requirement: "Sign in once account services are enabled to view personal activity." },
  "/settings": { title: "Settings", description: "Manage mobility preferences, notification settings, and privacy choices.", requirement: "Account preferences are stored once authentication is enabled." },
};
