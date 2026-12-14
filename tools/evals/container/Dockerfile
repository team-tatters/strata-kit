# Container for a clean RED (MB-strata-kit-2026-002, order 2026.10.31-04): nothing of the host's Claude setup is
# inside — no user CLAUDE.md, no memory, no plugins or skills, no STRATA_* variables — and the fixture lives at /work,
# so no path names strata-kit. Login comes from CLAUDE_CODE_OAUTH_TOKEN at run time; no credential is baked in.
#
# Stage 2 of the effect comparison (order 2026.12.09-01, tools/evals/run_bundle.sh) adds what bundle A needs:
#   Go, pinned (GOTOOLCHAIN=local, so `go` never fetches another toolchain); shop-api is Go, standard library only
#   PyYAML, numpy and mcp — the kit arm's plugin runs its hooks and its knowledge-base MCP server on this python
#     (STRATA_PYTHON=/usr/bin/python3, passed in the kit arm only); versions as in the kit's uv.lock
#   --effort needs a recent Claude Code; 2.1.340 is the version the effort flag was checked on
# Both arms run on this one image. Answers, hidden tests and the judging tools are never copied in.
#
#   docker build -t strata-eval tools/evals/container
FROM node:22-slim
ARG CLAUDE_CODE_VERSION=2.1.340
ARG GO_VERSION=1.25.6
ARG TARGETARCH
RUN apt-get update && apt-get install -y --no-install-recommends git python3 python3-pip ca-certificates curl \
 && rm -rf /var/lib/apt/lists/* \
 && curl -fsSL "https://go.dev/dl/go${GO_VERSION}.linux-${TARGETARCH:-amd64}.tar.gz" | tar -C /usr/local -xz \
 && pip3 install --no-cache-dir --break-system-packages pyyaml==6.0.3 numpy==2.4.6 mcp==2.3.0 \
 && npm install -g @anthropic-ai/claude-code@${CLAUDE_CODE_VERSION} \
 && useradd -m runner
ENV PATH=/usr/local/go/bin:$PATH GOTOOLCHAIN=local
USER runner
# the work tree is a bind mount owned by the host user: let git use it
RUN git config --global user.name eval && git config --global user.email eval@example.invalid \
 && git config --global --add safe.directory '*'
WORKDIR /work
