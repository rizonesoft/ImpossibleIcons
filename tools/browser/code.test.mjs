/* The code that people copy for React and Vue, run by React and Vue themselves: node --test tools/browser/code.test.mjs [after the website is built]
   What each draws has every element and every attribute of the drawing, and hands on what its user gives it. */
import assert from 'node:assert/strict';
import {readdirSync, readFileSync} from 'node:fs';
import {join} from 'node:path';
import test from 'node:test';
import {parse} from '@vue/compiler-sfc';
import {transformSync} from 'esbuild';
import * as React from 'react';
import {renderToStaticMarkup} from 'react-dom/server';
import {createSSRApp} from 'vue/dist/vue.cjs.js';
import {renderToString} from 'vue/server-renderer';

const site = new URL('../../build/site/', import.meta.url).pathname, names = readdirSync(join(site, 'svg')).filter(n => /^[a-z0-9_]+\.svg$/.test(n)).map(n => n.slice(0, -4)), read = path => readFileSync(join(site, path), 'utf8');
/* Each tag with its attributes in one order; how an element without content is closed is the same drawing. */
const parts = text => [...text.replace(/<!--.*?-->/gs, '').matchAll(/<(\/?)([\w:]+)((?:\s+[\w:-]+="[^"]*")*)\s*(\/?)>/g)].filter(m => !m[1]).map(m => [m[2], Object.fromEntries([...m[3].matchAll(/([\w:-]+)="([^"]*)"/g)].map(a => [a[1], a[2]]))]);
const react = code => { const module = {exports: {}}; new Function('module', 'exports', 'React', transformSync(code, {loader: 'jsx', format: 'cjs', jsx: 'transform', logLevel: 'error'}).code)(module, module.exports, React); return module.exports.default; };
function vue(code) { const {descriptor, errors} = parse(code); assert.deepEqual(errors, []); return {template: descriptor.template.content, compilerOptions: {onWarn: w => { throw w; }}}; }

test('every icon as code for React is its drawing', () => {
  assert.ok(names.length > 160);
  for (const name of names) assert.deepEqual(parts(renderToStaticMarkup(React.createElement(react(read(`code/${name}.jsx`))))), parts(read(`svg/${name}.svg`)), name);
});
test('every icon as code for Vue is its drawing', async () => {
  for (const name of names) assert.deepEqual(parts(await renderToString(createSSRApp(vue(read(`code/${name}.vue`))))), parts(read(`svg/${name}.svg`)), name);
});
test('a size and a label reach the drawing, and icons stand side by side', async () => {
  const [a, b] = ['mail', 'folder_music'].map(n => react(read(`code/${n}.jsx`))), together = renderToStaticMarkup(React.createElement('p', null, React.createElement(a, {width: 24, 'aria-label': 'Mail'}), React.createElement(b)));
  assert.match(together, /<svg[^>]* width="24"[^>]* aria-label="Mail"/);
  const ids = [...together.matchAll(/ id="([^"]+)"/g)].map(m => m[1]); assert.equal(new Set(ids).size, ids.length);
  for (const [, used] of together.matchAll(/url\(#([^)]+)\)/g)) assert.ok(ids.includes(used), used);
  const page = {components: {Mail: vue(read('code/mail.vue'))}, template: '<p><Mail width="24" aria-label="Mail"/></p>'};
  assert.match(await renderToString(createSSRApp(page)), /<svg[^>]* width="24"[^>]* aria-label="Mail"/);
});
