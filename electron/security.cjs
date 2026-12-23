const path = require('node:path');
const { pathToFileURL } = require('node:url');
const APP_URL = 'argus://workspace/index.html';
const socialDomains = ['tiktok.com', 'instagram.com', 'youtube.com', 'youtu.be', 'x.com', 'twitter.com'];

function externalSocialUrl(raw) {
  try {
    const url = new URL(raw);
    const host = url.hostname.toLowerCase().replace(/\.$/, '');
    if (url.protocol !== 'https:' || url.username || url.password || url.port) return null;
    return socialDomains.some(domain => host === domain || host.endsWith('.' + domain)) ? url.href : null;
  } catch { return null; }
}

function assetUrl(raw, root) {
  try {
    const url = new URL(raw);
    if (url.protocol !== 'argus:' || url.host !== 'workspace' || url.username || url.password) return null;
    const name = decodeURIComponent(url.pathname);
    if (name.includes('\\') || name.includes('\0') || name.split('/').includes('..')) return null;
    const target = path.resolve(root, '.' + name);
    const relative = path.relative(root, target);
    if (!relative || relative.startsWith('..') || path.isAbsolute(relative)) return null;
    return pathToFileURL(target).href;
  } catch { return null; }
}
module.exports = { APP_URL, externalSocialUrl, assetUrl };
