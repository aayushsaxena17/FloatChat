// The three.js ocean behind the dashboard hero and the sign-in page (ADR-0076, ADR-0092).
import { useEffect, useRef, useState, type RefObject } from "react";

/** Whether this browser can draw the scene at all; jsdom and text browsers cannot. */
function canRenderScene(): boolean {
  if (typeof window === "undefined") return false;
  if (!("WebGLRenderingContext" in window)) return false;
  try {
    const probe = document.createElement("canvas");
    return Boolean(probe.getContext("webgl2") ?? probe.getContext("webgl"));
  } catch {
    return false;
  }
}

function prefersStill(): boolean {
  return (
    typeof window !== "undefined" &&
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

/**
 * The scene mounts after the first paint and only where WebGL exists; three.js arrives in
 * its own chunk (ADR-0076). Until then the hero shows its sky-to-water poster, which is also
 * the whole hero where the scene cannot run.
 */
export function OceanScene({
  copy,
  hero,
}: {
  copy?: RefObject<HTMLElement | null>;
  hero?: RefObject<HTMLElement | null>;
}) {
  const host = useRef<HTMLDivElement>(null);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const container = host.current;
    if (!container || !canRenderScene()) return;
    let dispose: (() => void) | undefined;
    let cancelled = false;
    void import("./oceanScene").then(({ mountOceanScene }) => {
      if (cancelled) return;
      try {
        dispose = mountOceanScene(container, {
          still: prefersStill(),
          copy: copy?.current,
          // Written straight to the element: it changes every frame while the sea moves.
          onWaterline: (fraction) =>
            hero?.current?.style.setProperty(
              "--waterline",
              `${(fraction * 100).toFixed(2)}%`,
            ),
          onReady: () => setReady(true),
        });
      } catch {
        // A lost or refused context leaves the poster in place.
      }
    });
    return () => {
      cancelled = true;
      dispose?.();
    };
  }, [copy, hero]);
  return (
    <div
      className="ocean-hero-scene"
      ref={host}
      data-ready={ready}
      aria-hidden="true"
    />
  );
}
