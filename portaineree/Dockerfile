FROM portainer/portainer-ee:2.45.6-alpine@sha256:afbe59ce68fb6849984a4e61c85180bebeb6b2cf51a1318fb20899299aca989b

ARG BUILD_ARCH
ARG BUILD_VERSION
ARG BUILD_REVISION

LABEL io.hass.arch="${BUILD_ARCH}" \
      io.hass.type="app" \
      io.hass.version="${BUILD_VERSION}" \
      org.opencontainers.image.source="https://github.com/ne1800/hass-portainer-ee" \
      org.opencontainers.image.revision="${BUILD_REVISION}" \
      org.opencontainers.image.version="${BUILD_VERSION}" \
      org.opencontainers.image.title="Portainer BE for Home Assistant OS" \
      org.opencontainers.image.description="Portainer Business Edition app for Home Assistant OS with signed amd64 and arm64 images." \
      org.opencontainers.image.documentation="https://github.com/ne1800/hass-portainer-ee/blob/main/portaineree/DOCS.md" \
      org.opencontainers.image.url="https://github.com/ne1800/hass-portainer-ee" \
      org.opencontainers.image.vendor="ne1800"

RUN apk add --no-cache tzdata

# Supervisor injects its API tokens into every app. Portainer does not need
# them, and GET /api/system/version returns the process environment to
# administrators, so start Portainer without them.
ENTRYPOINT ["/usr/bin/env", "-u", "SUPERVISOR_TOKEN", "-u", "HASSIO_TOKEN", "/portainer"]
