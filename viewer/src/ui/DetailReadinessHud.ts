import type { DetailReadinessSummary } from "../types";

export function renderDetailReadiness(
  container: HTMLElement,
  summary: DetailReadinessSummary | undefined,
  drawCalls: number,
  triangles: number,
): void {
  if (!summary) {
    container.textContent = `Draw calls: ${drawCalls} · Tris: ${(triangles / 1000).toFixed(1)}k`;
    return;
  }
  const dcClass = drawCalls < 250 ? "badge-green" : "badge-warn";
  container.innerHTML = `
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:0.35rem;font-size:0.7rem;margin-bottom:0.35rem;">
      <div><span style="color:#94a3b8;">T1-T2 Facade</span><div class="mono">${summary.pct_t1_t2_facade.toFixed(0)}%</div></div>
      <div><span style="color:#94a3b8;">C1-C2 Color</span><div class="mono">${summary.pct_c1_c2_color.toFixed(0)}%</div></div>
      <div><span style="color:#94a3b8;">LoD2.5/3</span><div class="mono">${summary.pct_lod25_or_lod3.toFixed(0)}%</div></div>
    </div>
    <div class="mono" style="font-size:0.68rem;color:#cbd5e1;">
      <span class="${dcClass}">Calls: ${drawCalls}/250</span> · Tris: ${(triangles / 1000).toFixed(1)}k
    </div>
  `;
}
