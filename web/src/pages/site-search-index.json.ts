import { buildSiteSearchIndex } from '../lib/content';

export function GET() {
  return new Response(JSON.stringify(buildSiteSearchIndex()), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
}
