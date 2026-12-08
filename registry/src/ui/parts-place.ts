// TanStack owns other routes. The virtual parts view owns both window and
// pane scrolling, so the router must not apply its onRendered top reset too.
export function ownsPartsScroll(pathname: string, search: Record<string, unknown>): boolean {
  return pathname === "/package/passive" && search.view === "api" && !search.item && !search.land;
}
