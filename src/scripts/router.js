import { dashboardPage } from "../pages/dashboard.js";
import { matchesPage } from "../pages/matches.js";
import { oddsPage } from "../pages/odds.js";
import { eventsPage } from "../pages/events.js";
import { sourcesPage } from "../pages/sources.js";

export const routes = {
  overview: true, matches: true, odds: true, events: true, sources: true
};
const pages = { overview: dashboardPage, matches: matchesPage, odds: oddsPage, events: eventsPage, sources: sourcesPage };
export function getPage(route) { return pages[route] || dashboardPage; }
