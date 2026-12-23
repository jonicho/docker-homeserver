FROM caddy:2.11.9-builder-alpine@sha256:9b3b78b3c3217d80a9c3b1ed0bef225f88a08b13b6ab49d2acb9c25236ce2d8b AS builder

# https://github.com/hslatman/caddy-crowdsec-bouncer/releases/tag/v0.15.2
RUN xcaddy build \
    --with github.com/hslatman/caddy-crowdsec-bouncer/http@e9d2bdeb4832a356f431db0f8cd5fdae94ec544b \
    --with github.com/hslatman/caddy-crowdsec-bouncer/appsec@e9d2bdeb4832a356f431db0f8cd5fdae94ec544b

FROM caddy:2.11.9-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 AS caddy

WORKDIR /

COPY --from=builder /usr/bin/caddy /usr/bin/caddy
