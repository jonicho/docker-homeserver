FROM caddy:2.11.9-builder-alpine@sha256:9b3b78b3c3217d80a9c3b1ed0bef225f88a08b13b6ab49d2acb9c25236ce2d8b AS builder

# https://github.com/hslatman/caddy-crowdsec-bouncer/releases/tag/v0.15.1
RUN xcaddy build \
    --with github.com/hslatman/caddy-crowdsec-bouncer/http@1b9a1b42e59c64bfc226a60f4ce9309f1e69d34b \
    --with github.com/hslatman/caddy-crowdsec-bouncer/appsec@1b9a1b42e59c64bfc226a60f4ce9309f1e69d34b

FROM caddy:2.11.9-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 AS caddy

WORKDIR /

COPY --from=builder /usr/bin/caddy /usr/bin/caddy
