// /favicon.svg, drawn from the same code as the header logo (src/lib/logo.js), in the small version.
import { BRAND } from '../lib/brand.js';
import { logoSvg } from '../lib/logo.js';

export const GET = () => new Response(logoSvg({ accent: BRAND.accent, size: 64, small: true, id: 'wk-fav' }), { headers: { 'Content-Type': 'image/svg+xml' } });
