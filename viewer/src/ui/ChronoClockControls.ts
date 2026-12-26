import type { HistoricalSnapshot, WeatherState } from "../types";

export function updateWeatherBadge(el: HTMLElement, state: WeatherState): void {
  const synthTag = state.snwdSynthesized ? " [synth]" : "";
  const rainTag = state.prcpMm > 0 ? ` · Rain ${state.prcpMm.toFixed(1)}mm` : "";
  const snowTag = state.snwdEffMm > 0 ? ` · Snow ${Math.round(state.snwdEffMm)}mm${synthTag}` : "";
  const lightTag = state.isBlackout
    ? " · BLACKOUT 21:36 EDT"
    : state.nightFactor > 0.25
      ? ` · ${state.lampKelvin}K ${state.lampEraLabel}`
      : "";
  el.textContent = `${state.isoDate} · ${state.tminC.toFixed(0)}/${state.tmaxC.toFixed(0)}°C${rainTag}${snowTag}${lightTag}`;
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
