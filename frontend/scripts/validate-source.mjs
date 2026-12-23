import fs from 'node:fs';
const env = fs.readFileSync(new URL('../src/vite-env.d.ts', import.meta.url), 'utf8');
const playground = fs.readFileSync(new URL('../src/pages/Playground.tsx', import.meta.url), 'utf8');
if (!env.includes('vite/client')) throw new Error('Vite client types are missing');
if (/useRef<\(\)=>void>\(\)/.test(playground)) throw new Error('useRef callback has no initial value');
console.log('frontend source regression checks passed');
