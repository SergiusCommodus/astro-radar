// Astro Radar live feed: a Cloudflare Worker that serves the launch feed (the same JSON the site builds into launches.json) from
// Launch Library 2, refreshed behind a 5 minute edge cache. See ../README.md.
import { handle, tick } from './handler.js';

export { FeedState } from './state.js';
export { AlertState } from './alertstate.js';
export { ErrorLog } from './errorlog.js';

export default {
  fetch(request, env, ctx) {
    return handle(request, env, ctx);
  },
  // launch alerts: every minute (wrangler.toml), see tick in handler.js
  scheduled(event, env, ctx) {
    ctx.waitUntil(tick(env));
  },
};
