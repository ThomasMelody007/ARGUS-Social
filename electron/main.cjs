const { app, BrowserWindow, protocol, net, session, shell } = require('electron');
const path = require('node:path');
const { APP_URL, assetUrl, externalSocialUrl } = require('./security.cjs');

const smoke = process.argv.includes('--smoke-test');
app.setName('ARGUS Social');
app.setPath('userData', path.join(app.getPath('appData'), smoke ? 'ARGUS Social Smoke Test' : 'ARGUS Social'));
protocol.registerSchemesAsPrivileged([{ scheme: 'argus', privileges: {
  standard: true, secure: true, supportFetchAPI: true, corsEnabled: true
} }]);

let window;
function openExternal(raw) {
  const destination = externalSocialUrl(raw);
  if (destination && !smoke) shell.openExternal(destination).catch(err => console.error('Could not open link:', err));
}
function createWindow() {
  window = new BrowserWindow({
    title: 'ARGUS Social', width: 1360, height: 900, minWidth: 720, minHeight: 540,
    backgroundColor: '#090d15', show: false, autoHideMenuBar: true,
    webPreferences: { contextIsolation: true, sandbox: true, nodeIntegration: false, webSecurity: true }
  });
  window.setMenu(null);
  window.webContents.setWindowOpenHandler(({ url }) => {
    openExternal(url);
    return { action: 'deny' };
  });
  window.webContents.on('will-navigate', (event, url) => {
    if (url !== APP_URL) { event.preventDefault(); openExternal(url); }
  });
  window.webContents.on('will-attach-webview', event => event.preventDefault());
  window.once('ready-to-show', () => { if (!smoke) window.show(); });
  window.on('closed', () => { window = null; });
  return window.loadURL(APP_URL);
}

async function run() {
  const root = path.join(app.getAppPath(), 'dist');
  protocol.handle('argus', request => {
    const target = assetUrl(request.url, root);
    return target ? net.fetch(target) : new Response('Not found', { status: 404 });
  });
  session.defaultSession.setPermissionRequestHandler((_webContents, _permission, callback) => callback(false));
  session.defaultSession.setPermissionCheckHandler(() => false);
  await createWindow();
  if (smoke) {
    const deadline = Date.now() + 15000;
    let ready = false;
    while (!ready && Date.now() < deadline) {
      ready = await window.webContents.executeJavaScript(`Boolean(document.querySelector('h1')?.textContent === 'Dashboard' && typeof crypto.randomUUID === 'function' && (() => { localStorage.setItem('smoke', 'ok'); const ok = localStorage.getItem('smoke') === 'ok'; localStorage.removeItem('smoke'); return ok; })())`);
      if (!ready) await new Promise(resolve => setTimeout(resolve, 200));
    }
    if (!ready) throw new Error('Desktop smoke test: dashboard or storage not ready');
    console.log('Desktop smoke test passed');
    app.exit(0);
  }
}
if (smoke) setTimeout(() => app.exit(1), 30000).unref();
app.whenReady().then(run).catch(err => { console.error(err); app.exit(1); });
app.on('window-all-closed', () => app.quit());
