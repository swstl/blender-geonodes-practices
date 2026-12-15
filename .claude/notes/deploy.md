# Deploy

- Dokploy project `claude` → application `geonodes-practices` (applicationId `7fleJvwHhZopDc4Wy9Xma`), GitHub provider, branch `main`, build type dockerfile (`Dockerfile`: nginx:alpine + `nginx.conf` + `COPY site/`). (2026-12-15)
- Auto-deploys on push, but only when the push touches `site/**`, `Dockerfile` or `nginx.conf` (watchPaths). After editing only `renders/`, no deploy runs, and none is needed.
- Domains: geonodes.swstl.no and geonodes.dogfetus.no, both `https: false`, `certificateType: none`, port 80 (Cloudflare does TLS).
- Cloudflare: with `nginx.conf` sending `Cache-Control: no-cache`, the edge revalidates every request. Cloudflare's Browser Cache TTL still tells browsers `max-age=14400`, so bump `data.js?v=N` in `index.html` whenever `data.js` changes. Re-rendered images keep their name and can be up to 4 h stale in browsers. (2026-12-15)
