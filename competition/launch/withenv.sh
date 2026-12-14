#!/bin/bash
# Kept as it ran: below this header, the file is as last saved where it ran (2026-12-05 02:39 UTC), with its two paths
# masked: <checkout> stands for the checkout and <scratch> for the folder it ran from.
# Every other shell file here runs its commands through it, so the keys in the checkout's .env reach them without being
# printed. It cannot run from here as it stands, because its two paths are masked.
# Load the checkout's .env into this process without echoing it, then run the command.
set -a
. <checkout>/.env >/dev/null 2>&1
set +a
# Credentials come from .env only, never from ~/.modal.toml.
export MODAL_CONFIG_PATH=<scratch>/modal-config-unused.toml
export MODAL_IMAGE_BUILDER_VERSION=2025.06
exec "$@"
