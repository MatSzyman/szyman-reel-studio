// Studio's isolated iframe has an opaque origin. Its storage getter can throw
// before a preview helper even gets to call getItem(). Keep data in this frame.
(() => {
  if (self === top || self.origin !== "null") return;
  try {
    if (window.localStorage) return;
  } catch (error) {
    if (error.name !== "SecurityError") throw error;
  }

  const entries = new Map();
  const storage = {
    get length() { return entries.size; },
    key(index) { return Array.from(entries.keys())[index >>> 0] ?? null; },
    getItem(key) { return entries.get(String(key)) ?? null; },
    setItem(key, value) { entries.set(String(key), String(value)); },
    removeItem(key) { entries.delete(String(key)); },
    clear() { entries.clear(); }
  };
  Object.defineProperty(window, "localStorage", {
    configurable: true, enumerable: true, get: () => storage
  });
})();