import { useEffect, useState } from "react";

/** estate_id → [latitude, longitude]; built by scripts/extract-estate-coords.py. */
export type EstateCoords = Record<string, [number, number]>;

let promise: Promise<EstateCoords> | null = null;

export function useEstateCoords() {
  const [data, setData] = useState<EstateCoords | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    if (!promise) {
      promise = fetch(`${import.meta.env.BASE_URL}data/latest/estate-coords.json`).then(
        (response) => {
          if (!response.ok) {
            throw new Error(`Could not load estate locations (${response.status})`);
          }
          return response.json() as Promise<EstateCoords>;
        },
      );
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
