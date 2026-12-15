# Deploy

- Dokploy project `claude` → application `geonodes-practices` (applicationId `7fleJvwHhZopDc4Wy9Xma`), GitHub provider, branch `main`, build type dockerfile (`Dockerfile`: nginx:alpine + `nginx.conf` + `COPY site/`). (2026-12-15)
- Auto-deploys on push, but only when the push touches `site/**`, `Dockerfile` or `nginx.conf` (watchPaths). After editing only `renders/`, no deploy runs, and none is needed.
- Domains: geonodes.swstl.no and geonodes.dogfetus.no, both `https: false`, `certificateType: none`, port 80 (Cloudflare does TLS).
- Cloudflare caches .js and .webp at the edge (4 h default). `nginx.conf` sends `Cache-Control: no-cache` so updates show at once. Objects cached before that fix stay stale until their TTL runs out, which is why `index.html` loads `data.js?v=2`. Bump the `v` only if a stale copy shows up again. (2026-12-15)
