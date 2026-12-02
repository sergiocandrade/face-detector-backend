#!/usr/bin/env bash
# Build the post_detection Lambda image for x86_64 and push it to ECR.
# The Lambda function must be configured with the x86_64 architecture.
#
# Usage (from anywhere):
#   scripts/publish_post_detection_lambda.sh
#
# Optional environment variables:
#   AWS_PROFILE    local AWS profile to push with      (default: default)
#   IMAGE_TAG      tag to push                          (default: current git commit)
#   PUSH_LATEST    also push the "latest" tag            (default: true)
set -euo pipefail

AWS_ACCOUNT_ID="407691532570"
AWS_REGION="us-east-2"
REPOSITORY="post_face"

AWS_PROFILE="${AWS_PROFILE:-default}"
PUSH_LATEST="${PUSH_LATEST:-true}"

REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
IMAGE="${REGISTRY}/${REPOSITORY}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DOCKERFILE="${ROOT_DIR}/docker/Dockerfile_Lambda_Post_Detection"

# x86_64 Lambda == Docker platform linux/amd64.
PLATFORM="linux/x86_64"

if [[ -z "${IMAGE_TAG:-}" ]]; then
  IMAGE_TAG="$(git -C "${ROOT_DIR}" rev-parse --short HEAD)"
  # Mark images built from uncommitted code so the tag doesn't claim to be that commit.
  if [[ -n "$(git -C "${ROOT_DIR}" status --porcelain -- src requirements.txt docker)" ]]; then
    IMAGE_TAG="${IMAGE_TAG}-dirty"
  fi
fi

TAGS=(--tag "${IMAGE}:${IMAGE_TAG}")
if [[ "${PUSH_LATEST}" == "true" ]]; then
  TAGS+=(--tag "${IMAGE}:latest")
fi

echo "==> Logging in to ${REGISTRY} (profile: ${AWS_PROFILE})"
aws ecr get-login-password --region "${AWS_REGION}" --profile "${AWS_PROFILE}" \
  | docker login --username AWS --password-stdin "${REGISTRY}"

echo "==> Building and pushing ${IMAGE}:${IMAGE_TAG} for ${PLATFORM}"
# --provenance=false: Lambda rejects images pushed as a multi-manifest index,
# which buildx creates by default when it attaches provenance attestations.
docker buildx build \
  --platform "${PLATFORM}" \
  --provenance=false \
  --file "${DOCKERFILE}" \
  "${TAGS[@]}" \
  --push \
  "${ROOT_DIR}"

DIGEST="$(aws ecr describe-images --region "${AWS_REGION}" --profile "${AWS_PROFILE}" \
  --repository-name "${REPOSITORY}" --image-ids imageTag="${IMAGE_TAG}" \
  --query 'imageDetails[0].imageDigest' --output text)"

echo "==> Pushed ${IMAGE}:${IMAGE_TAG}"
echo "    Digest: ${DIGEST}"
echo "    Image URI for Lambda: ${IMAGE}@${DIGEST}"
