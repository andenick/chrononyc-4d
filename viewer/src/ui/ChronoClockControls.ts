import type { HistoricalSnapshot, WeatherState } from "../types";

export function updateWeatherBadge(el: HTMLElement, state: WeatherState, details: HTMLElement): void {
  const { isoDate, coverage, tminC, tmaxC, prcpMm, snowMm, snwdEffMm } = state;
  const fields = [isoDate, "Central Park"];
  const notes = [coverage
    ? `NOAA USW00094728 · ${coverage.start} to ${coverage.end}.`
    : "NOAA USW00094728 unavailable. Reload to retry."];
  if (prcpMm === null) {
    fields.push("Weather unavailable");
    if (coverage) notes.push("Selected day outside the station record.");
  } else {
    fields.push(tminC === null || tmaxC === null ? "Temperature unavailable" : `${tminC} / ${tmaxC} °C`);
    if (prcpMm > 0) fields.push(`Precip ${prcpMm} mm`);
    if (snowMm) fields.push(`Snowfall ${snowMm} mm`);
    if (snwdEffMm !== null) fields.push(`${state.snwdSynthesized ? "Estimated depth" : "Snow depth"} ${snwdEffMm} mm`);
    if (snowMm === null) notes.push("Snowfall unavailable.");
    if (state.snwdSynthesized) notes.push("Snow depth estimated from earlier snow, snowfall and melt.");
  }
  if (state.isBlackout) fields.push("Blackout · 21:36 EDT");
  el.textContent = fields.join(" · ");
  details.textContent = notes.join(" ");
}

export function renderMomentPresets(
  container: HTMLElement,
  snapshots: HistoricalSnapshot[],
  onSelect: (snap: HistoricalSnapshot) => void,
): void {
  container.innerHTML = "";
  for (const snap of snapshots) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn";
    btn.title = snap.title;
    btn.textContent = snap.label;
    btn.addEventListener("click", () => onSelect(snap));
    container.appendChild(btn);
  }
}
