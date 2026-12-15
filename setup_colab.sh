#!/usr/bin/env bash
set -euo pipefail
python -m pip install -q -r requirements.txt
apt-get -qq update
apt-get -qq install -y ffmpeg fonts-dejavu-core libxi6 libxrender1 libxfixes3 libxkbcommon0 libgl1 libsm6 libxxf86vm1 xz-utils
cd /content
name=blender-4.3.2-linux-x64
if [[ ! -x $name/blender ]]; then
    curl -fSL --retry 3 "https://download.blender.org/release/Blender4.3/$name.tar.xz" -o "$name.tar.xz"
    echo "4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6  $name.tar.xz" | sha256sum -c -
    tar xf "$name.tar.xz"
fi
ln -sf "/content/$name/blender" /usr/local/bin/blender
blender --version
