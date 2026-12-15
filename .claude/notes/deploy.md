# Deploy

- Dokploy project `claude` → application `geonodes-practices` (applicationId `7fleJvwHhZopDc4Wy9Xma`), GitHub provider, branch `main`, build type dockerfile (`Dockerfile`: nginx:alpine + `COPY site/`). (2026-12-15)
- Auto-deploys on push, but only when the push touches `site/**` or `Dockerfile` (watchPaths). After editing only `renders/`, no deploy runs, and none is needed.
- Domains: geonodes.swstl.no and geonodes.dogfetus.no, both `https: false`, `certificateType: none`, port 80 (Cloudflare does TLS).
