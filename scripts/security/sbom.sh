#!/usr/bin/env sh
# Stage 7 (ADR-0089): scan the two images for fixed CRITICAL and HIGH findings and write
# CycloneDX SBOMs under sbom/ (ignored by git). The same Trivy image and flags run in CI.
set -eu
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
TRIVY_IMAGE=${TRIVY_IMAGE:-aquasec/trivy:0.69.1}
mkdir -p "$ROOT/sbom"
for image in floatchat-api:local floatchat-web:local; do
  name=$(echo "$image" | cut -d: -f1)
  docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
    -v "$ROOT/.trivyignore.yaml:/.trivyignore.yaml:ro" -v "$ROOT/sbom:/sbom" \
    "$TRIVY_IMAGE" image --ignorefile /.trivyignore.yaml --severity HIGH,CRITICAL \
    --ignore-unfixed --exit-code 1 --format table "$image"
  docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v "$ROOT/sbom:/sbom" \
    "$TRIVY_IMAGE" image --format cyclonedx --output "/sbom/$name.cdx.json" "$image"
done
echo "SBOMs written under sbom/"
