const { test } = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { externalSocialUrl, assetUrl } = require('./security.cjs');
test('only supported HTTPS social URLs open externally', () => {
  for (const url of ['https://www.tiktok.com/@example','https://instagram.com/example','https://youtu.be/abc','https://x.com/example']) assert.ok(externalSocialUrl(url));
  for (const url of ['https://x.com.evil.test/a','http://x.com/a','file:///secret','javascript:alert(1)','https://evil.test@x.com/a','https://x.com:123/a']) assert.equal(externalSocialUrl(url), null);
});
test('app scheme serves only files under dist', () => {
  const root = path.resolve('dist');
  assert.equal(assetUrl('argus://workspace/index.html', root), pathToFileURL(path.join(root,'index.html')).href);
  for (const url of ['argus://other/index.html','https://workspace/index.html','argus://workspace/%2e%2e%2fsecret','argus://workspace/%5csecret','argus://workspace/%00','argus://workspace/']) assert.equal(assetUrl(url,root),null);
});
