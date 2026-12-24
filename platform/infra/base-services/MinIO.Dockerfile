# Synthetic lab image built from the upstream archived source tag.
FROM golang:1.24-bookworm AS build
RUN CGO_ENABLED=0 go install github.com/minio/minio@RELEASE.2025-10-15T17-29-55Z

FROM buildpack-deps:bookworm-curl
COPY --from=build /go/bin/minio /usr/local/bin/minio
RUN install -d -o 10001 -g 10001 -m 0750 /data
ENV HOME=/data
USER 10001:10001
ENTRYPOINT ["/bin/sh", "-ec", "MINIO_ROOT_USER=$(cat \"$MINIO_ROOT_USER_FILE\"); MINIO_ROOT_PASSWORD=$(cat \"$MINIO_ROOT_PASSWORD_FILE\"); : \"${MINIO_ROOT_USER:?}\" \"${MINIO_ROOT_PASSWORD:?}\"; export MINIO_ROOT_USER MINIO_ROOT_PASSWORD; exec minio \"$@\"", "minio"]
