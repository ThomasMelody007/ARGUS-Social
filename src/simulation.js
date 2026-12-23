export function simulateEngagement({ views = 0, likes = 0, followers = 0, steps = 12, seed = 17 } = {}) {
  const safe = [views, likes, followers, steps].every(v => Number.isInteger(v) && v >= 0);
  if (!safe || steps > 100 || Math.max(views, likes, followers) > 1000000) throw new Error('Simulation values must be non-negative integers within allowed limits.');
  let state = (seed >>> 0) || 1;
  function random() { state = (1664525 * state + 1013904223) >>> 0; return state / 4294967296; }
  const data = [{ step: 0, views: 0, likes: 0, followers: 0 }];
  for (let i = 1; i <= steps; i++) {
    const progress = i / steps;
    const fluctuate = () => Math.min(1, Math.max(0, progress + (random() - .5) * .09));
    data.push({ step: i, views: Math.round(views * fluctuate()), likes: Math.round(likes * fluctuate()), followers: Math.round(followers * fluctuate()) });
  }
  data[data.length - 1] = { step: steps, views, likes, followers };
  return data;
}
