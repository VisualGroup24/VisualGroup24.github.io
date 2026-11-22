import { useEffect, useState } from "react";

export type MtrWalk = Record<string, { minutes: number; metres: number; station: string }>;

let promise: Promise<MtrWalk> | null = null;

/**
 * Computed walk times for estates whose listing text states no MTR distance.
 * Built by scripts/compute-mtr-walk.py; the stated value always wins when present.
 */
export function useMtrWalk() {
  const [data, setData] = useState<MtrWalk | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    if (!promise) {
      promise = fetch(`${import.meta.env.BASE_URL}data/latest/mtr-walk.json`).then((response) => {
        if (!response.ok) {
          throw new Error(`Could not load MTR walk estimates (${response.status})`);
        }
        return response.json() as Promise<MtrWalk>;
      });
    }
    promise
      .then((payload) => {
        if (!cancelled) setData(payload);
      })
      .catch((reason: unknown) => {
        if (!cancelled) setError(reason instanceof Error ? reason.message : String(reason));
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return { data, error };
}
