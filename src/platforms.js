export const PLATFORMS = ['TikTok', 'Instagram', 'YouTube', 'X'];
const domainRules = {
  TikTok: ['tiktok.com'],
  Instagram: ['instagram.com'],
  YouTube: ['youtube.com', 'youtu.be'],
  X: ['x.com', 'twitter.com']
};
function domainMatches(host, allowed) { return allowed.some(root => host === root || host.endsWith('.' + root)); }
export function resolveLink(raw) {
  let url;
  try { url = new URL(raw.trim()); } catch { return { error: 'Enter a complete URL starting with https://' }; }
  if (url.protocol !== 'https:') return { error: 'Only secure https:// links are supported.' };
  const host = url.hostname.toLowerCase().replace(/\.$/, '');
  const platform = PLATFORMS.find(name => domainMatches(host, domainRules[name]));
  if (!platform) return { error: 'Only TikTok, Instagram, YouTube and X links are supported.' };
  const path = url.pathname;
  const profile = platform === 'YouTube' ? /^\/@[^/]+\/?$|^\/(channel|user|c)\/[^/]+\/?$/.test(path)
    : platform === 'TikTok' ? /^\/@[^/]+\/?$/.test(path)
    : platform === 'Instagram' ? /^\/[^/]+\/?$/.test(path) && !/^\/(p|reel|reels|stories|tv|explore)\//.test(path)
    : /^\/[^/]+\/?$/.test(path) && !/^\/(i|home|explore|search|settings|intent|notifications|messages)\/?$/.test(path);
  const video = platform === 'YouTube' ? /^(\/watch|\/shorts\/|\/live\/)/.test(path) || host === 'youtu.be'
    : platform === 'TikTok' ? /\/video\/\d+/.test(path)
    : platform === 'Instagram' ? /^\/(p|reel|reels|tv)\//.test(path)
    : /^\/[^/]+\/status\/\d+/.test(path);
  if (!profile && !video) return { error: 'Use a recognised public profile or video link.' };
  const clean = new URL(url); clean.hash = ''; clean.search = platform === 'YouTube' && path === '/watch' ? '?v=' + encodeURIComponent(url.searchParams.get('v') || '') : '';
  if (platform === 'YouTube' && path === '/watch' && !url.searchParams.get('v')) return { error: 'YouTube watch links need a video ID.' };
  return { platform, kind: profile ? 'profile' : 'video', url: clean.toString() };
}
