# The SBOM image: the content of one commit in at /src, one CycloneDX file out
# at /out/sbom.cdx.json. Built on the machine that uses it; never pushed.
#
# Everything is pinned: both base images by digest, the generator and the two
# parsers by package-lock.json. Change a pin only to a release that is at
# least two weeks old, and write down its date in README.md.

# Go 1.26.9 (the go command is the one program the generator may call).
FROM golang:1.26.9-bookworm@sha256:d9c68c2c51161e12fd77e4c6320687c9cd86e1af1e3ad6e6cd63ff970641453c AS go

# Node 22.23.3.
FROM node:22.23.3-bookworm-slim@sha256:3ed98443660ff48413b5af19ecefce3b9d50845a901a43420d47cc63a9fddbe9

COPY --from=go /usr/local/go /usr/local/go
# Root certificates, for the Go module proxy when a run has the network.
COPY --from=go /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt

WORKDIR /opt/sbom
COPY package.json package-lock.json .npmrc ./
# .npmrc: no install script runs, no optional native add-on is installed.
RUN npm ci && npm cache clean --force
COPY bin ./bin
COPY lib ./lib
COPY libexec ./libexec

ENV PATH=/usr/local/go/bin:/usr/local/bin:/usr/bin:/bin \
    NODE_ENV=production \
    NO_UPDATE_NOTIFIER=1

# Not root, and no account of the base image either. A caller that needs the
# output file to belong to someone passes --user.
USER 65532:65532
WORKDIR /tmp
ENTRYPOINT ["node", "/opt/sbom/bin/make.mjs", "--src", "/src", "--out", "/out/sbom.cdx.json"]
