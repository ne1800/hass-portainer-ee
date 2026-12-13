# Changelog
All notable changes to this project will be documented in this file.

## [2.45.6.1]

### Changed

- Updated Portainer Business Edition to 2.45.6 (LTS).
- Adopted the newest patch of the current LTS line.
- Pinned server and agent images immutably by manifest digest.
- Official release: https://github.com/portainer/portainer/releases/tag/2.45.6

## [2.45.5.1] - 2026-12-12

### Changed

- Update Portainer Business Edition and the matching Edge Agent to 2.45.5 LTS
  and pin both base images by manifest digest. Upstream 2.45.5 is a security
  release with WebSocket origin checks, several access control fixes and
  updates of Go, `containerd`, `golang.org/x/net` and `klauspost/compress`.
  Official release: https://github.com/portainer/portainer/releases/tag/2.45.5
- Start Portainer without the Supervisor API tokens (`SUPERVISOR_TOKEN` and
  `HASSIO_TOKEN`). Portainer does not use them, and `GET /api/system/version`
  returned them to Portainer administrators as part of the process
  environment.
- The update check now also proposes later patches of the current LTS line;
  a newer STS release still takes priority. Update tooling keeps explicit
  `null` values in the app metadata.
- Reassess the temporary HIGH findings with a new Trivy scan: three are fixed
  upstream (`golang.org/x/net` and two `containerd` daemon findings), six
  remain unchanged and one is new (`go-openapi/swag/yamlutils`, a YAML alias
  expansion denial of service). There are no CRITICAL findings.
- Upstream 2.45.5 contains breaking changes: cookie-authenticated console,
  exec and attach WebSockets require a matching `Origin` (an HTTPS reverse
  proxy must forward the original `Host` header; this app does not expose
  `TRUSTED_ORIGINS`), Edge IDs with path operators are refused, and custom
  templates follow their access control. Review the upstream release notes
  before upgrading.

## [2.45.4.1] - 2026-11-25

### Changed

- Update Portainer Business Edition and the matching Edge Agent to 2.45.4 LTS
  and pin both base images by manifest digest. Upstream 2.45.3 and 2.45.4 fix
  several Go toolchain and `golang.org/x/net` vulnerabilities, including two
  Critical ones.
- Move the LTS security bridge target to 2.45.4.
- Reassess the temporary HIGH findings with a new Trivy scan: four are fixed
  upstream, six remain unchanged and three are new (`containerd` client
  libraries and `golang.org/x/net`). The nine remaining findings require
  explicit owner acceptance before publication.
- Upstream 2.45.3 and 2.45.4 contain breaking changes (eMudhra CA distrust,
  network access checks for non-administrator stacks, Kubernetes role
  enforcement). Review the upstream release notes before upgrading.

## [2.45.2.2] - 2026-10-15

### Changed

- Fix no-update checks and future update preparation; preserve manual review
  commits on automated update branches.
- Require successful CI for the release commit and verify signed native images
  with explicit amd64/arm64 vulnerability scans before publishing the app index.
- Add accurate OCI metadata and package descriptions, and clarify installation,
  HTTPS, licensing, backups and private security reporting.
- Simplify redundant tool wrappers while retaining the pinned Mise environment.
- Keep Portainer Server and Edge Agent at 2.45.2 LTS with unchanged base digests.
  Reassess the existing temporary HIGH findings without extending their expiry.

## [2.45.2.1] - 2026-10-14

### Geändert

- Portainer Business Edition und den passenden Edge Agent auf 2.45.2 LTS
  aktualisiert und beide Basisimages durch Manifest-Digests festgeschrieben.
- Die konfigurierte Sicherheitsbrücke von 2.44 STS direkt auf den aktuellen
  LTS-Patchstand angehoben; GHSA-jxhm-qq8x-v4c6 ist darin behoben.
- Die Sicherheitsausnahmen anhand eines neuen Trivy-Scans neu bewertet.
  Die Freigabe der verbleibenden zehn HIGH-Befunde ist vor Veröffentlichung
  ausdrücklich erforderlich.

## [2.44.0.1] - 2026-08-23

### Changed

- Updated Portainer Business Edition to STS version 2.44.0.
- Prepared an immutable multi-architecture image for `amd64` and `aarch64`.
- Documented the temporarily accepted GHSA-jxhm-qq8x-v4c6 advisory; the
  security bridge to 2.45.0 remains mandatory as soon as matching server and
  agent images are available.

## [v2026.7.0] - 2026-07-25

### Changed
- Updated to Portainer CE v2.39.5.

## [v2026.3.0] - 2026-03-20

### Changed
- Updated to Portainer CE v2.39.1.

## [v2026.2.0] - 2026-02-11

### Changed
- Updated to Portainer-BE v2.33.7.

## [v2026.1.0] - 2026-01-20

### Changed
- Updated to Portainer-BE v2.33.6.

## [v2025.12.1] - 2025-12-07

### Changed
- Updated to Portainer-BE v2.33.5.
- The UI can not to be accessed from within the HA add-on screen, as the HA ingress is currently incompatible with the new Portainer UI. You will need to configure the add-on to expose the HTTP/HTTPS ports.

## [v2025.7.0] - 2025-07-30

### Changed
- Updated to Portainer-BE v2.27.9.

## [v2025.5.0] - 2025-05-28

### Changed
- Updated to Portainer-BE v2.27.6.

## [v2025.3.0] - 2025-03-12

### Changed
- Updated to Portainer-BE v2.27.1.

## [v2024.12.0] - 2024-12-01

### Changed
- Updated to Portainer-BE v2.21.4.

## [v2024.9.0] - 2024-09-01

### Changed
- Updated to Portainer-BE v2.21.0.

## [v2024.5.1] - 2024-05-03

### Changed
- Updated to Portainer-BE v2.20.2.

## [v2023.12.0] - 2023-12-09

### Changed
- Updated to Portainer-BE v2.19.4.

## [v2023.11.2] - 2023-11-22

### Changed
- Updated to Portainer-BE v2.19.3.

## [v2023.11.2] - 2023-11-17

### Added
- Added port 9443 for optional HTTPS access to the UI.

## [v2023.11.1] - 2023-11-16

### Added
- Initial version based on Portainer-BE v2.19.2.
