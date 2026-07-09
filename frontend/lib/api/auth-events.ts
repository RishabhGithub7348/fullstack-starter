// A tiny pub/sub so the axios client can signal "401 happened" without importing
// React. The AuthSessionListener subscribes and redirects to /login.
type Listener = () => void;
const listeners = new Set<Listener>();

export function onUnauthorized(listener: Listener): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export function emitUnauthorized(): void {
  for (const listener of listeners) listener();
}
