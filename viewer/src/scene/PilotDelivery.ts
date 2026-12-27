import type { Tile, TilesRenderer } from "3d-tiles-renderer";
import pins from "./pilotPins.json";

function uid(tile: Tile) {
  return (tile.extras as {building_uid?: string})?.building_uid;
}

// Only private review builds use the staged pilot trees. Neither the upstream
// leaf recipe cache nor viewer/public identifies the bytes served in review.
function verifier(root: string) {
  const base = new URL(".", new URL(root, document.baseURI));
  const zone = base.pathname.split("/").at(-2) as keyof typeof pins;
  const files: Record<string, string> = pins[zone] ?? {};
  return async (url: string, options: RequestInit) => {
    const absolute = new URL(url, document.baseURI).href;
    const key = absolute.slice(base.href.length);
    if (!absolute.startsWith(base.href) || !Object.hasOwn(files, key)) {
      throw new Error("Unlisted pilot asset");
    }
    // The same deadline covers response headers and a stalled or partial body.
    // Keep cancellations from a changing camera distinct from failed transfers.
    const controller = new AbortController();
    const cancel = () => controller.abort();
    const parent = options.signal;
    if (parent?.aborted) cancel();
    parent?.addEventListener("abort", cancel, { once: true });
    const timer = setTimeout(cancel, 20000);
    let data: ArrayBuffer;
    try {
      const response = await fetch(url, { ...options, signal: controller.signal, cache: "no-cache", redirect: "error" });
      if (!response.ok) throw new Error(`Pilot HTTP ${response.status} for ${key}`);
      data = await response.arrayBuffer();
    } catch (error) {
      // The renderer silently discards AbortError. A timeout needs visible retry.
      if (controller.signal.aborted && !parent?.aborted) throw new Error("Pilot timeout for " + key);
      throw error;
    } finally {
      clearTimeout(timer);
      parent?.removeEventListener("abort", cancel);
    }
    const [size, hash] = files[key].split(":");
    if (data.byteLength !== Number(size)) throw new Error("Pilot length mismatch for " + key);
    const bytes = new Uint8Array(await crypto.subtle.digest("SHA-256", data));
    const actual = Array.from(bytes, b => b.toString(16).padStart(2, "0")).join("");
    if (actual !== hash) throw new Error("Pilot checksum mismatch for " + key);
    return key === "tileset.json" ? JSON.parse(new TextDecoder().decode(data)) : data;
  };
}

export class PilotDelivery {
  readonly requested = new Set<string>();
  readonly drawn = new Set<string>();
  readonly failed = new Map<string, Tile>();
  // The warning persists until a good model arrives, but an already requeued
  // tile must never be removed a second time while its replacement is loading.
  private retryable = new Set<Tile>();
  private rootRetryable = false;
  get canRetry() { return this.rootRetryable || this.retryable.size > 0; }
  private resident = new Set<Tile>();
  rootFailed = false;
  private last = "";

  constructor(private tiles: TilesRenderer, root: string) {
    if (import.meta.env.MODE === "review") {
      tiles.registerPlugin({ name: "PrivatePilotVerification", fetchData: verifier(root) });
    }
    tiles.addEventListener("tile-download-start", ({tile}) => {
      const id = uid(tile);
      this.retryable.delete(tile);
      if (id) this.requested.add(id);
    });
    tiles.addEventListener("load-error", ({tile}) => {
      const id = tile && uid(tile);
      if (id && tile) {
        this.failed.set(id, tile);
        this.retryable.add(tile);
      } else {
        this.rootRetryable = this.rootFailed = true;
      }
    });
    tiles.addEventListener("load-tileset", () => { this.rootFailed = this.rootRetryable = false; });
    tiles.addEventListener("load-model", ({tile}) => {
      this.resident.add(tile);
      const id = uid(tile);
      if (id) this.failed.delete(id);
    });
    tiles.addEventListener("dispose-model", ({tile}) => this.resident.delete(tile));
  }

  retry(evict: boolean) {
    // Releasing the failed cache entries is essential. The renderer's state
    // reset alone can leave the failed objects occupying their original slots.
    if (!evict && !this.canRetry) return;
    for (const tile of this.retryable) this.tiles.lruCache.remove(tile);
    this.retryable.clear();
    this.rootRetryable = false;
    if (evict) for (const tile of this.resident) this.tiles.lruCache.remove(tile);
    this.tiles.resetFailedTiles();
    this.last = "";
  }

  publish(loaded: number, eligible: number, attached: number, publish: (text:string, issue:string, retryable:boolean) => void) {
    const issue = this.rootFailed ? "Building index unavailable" :
      this.failed.size ? `${this.failed.size} model${this.failed.size === 1 ? "" : "s"} unavailable` : "";
    const text = `${this.requested.size} requested · ${this.failed.size} unavailable · ${loaded} loaded · ` +
      `${eligible} date eligible · ${attached} attached · ${this.drawn.size} drawn`;
    const key = text + issue + this.canRetry;
    if (this.last === key) return;
    this.last = key;
    publish(text, issue, this.canRetry);
  }
}
