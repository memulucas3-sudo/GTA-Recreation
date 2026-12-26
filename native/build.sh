#!/bin/bash
# Builds the motion library for this machine and for Android phones (arm64). Needs clang and lld only: no NDK, no C library.
cd "$(dirname "$0")"; OUT=../game/native; mkdir -p $OUT
C="-O3 -std=c++17 -ffreestanding -fno-exceptions -fno-rtti -fno-threadsafe-statics -fno-stack-protector -fno-math-errno -ffp-contract=fast -fno-trapping-math -fvisibility=hidden -fPIC -Wall -Wextra -Wno-missing-field-initializers -Wno-misleading-indentation"
L="-shared -nostdlib -fuse-ld=lld -Wl,-soname,libmotion.so -Wl,--build-id=none -Wl,-z,noexecstack -Wl,--no-undefined -Wl,-z,max-page-size=16384"
clang++ $C -msse4.2 motion.cpp godot.cpp $L -o $OUT/libmotion.linux.x86_64.so || exit 1
clang++ --target=aarch64-linux-android24 $C -march=armv8-a motion.cpp godot.cpp $L -o $OUT/libmotion.android.arm64.so || exit 1
ls -la $OUT/*.so | awk '{print $5, $9}'
