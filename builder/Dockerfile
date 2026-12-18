FROM debian:trixie
RUN sed -i 's/Components: main/Components: main contrib non-free non-free-firmware/' /etc/apt/sources.list.d/debian.sources \
 && apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install --no-install-recommends -y \
    mmdebstrap squashfs-tools xorriso mtools dosfstools grub-common grub2-common grub-efi-ia32-bin grub-efi-amd64-bin grub-pc-bin \
    librsvg2-bin python3-fonttools python3-pil python3-numpy fontconfig npm curl ca-certificates xz-utils unzip rsync ovmf-ia32 e2fsprogs git \
 && rm -rf /var/lib/apt/lists/*
