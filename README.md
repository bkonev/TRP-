# TRP++

Temporal resolution prover implemented in C++.

Formulas of propositional linear-time temporal logic can be translated into
the prover's input format with the clausifier in [`Clausifier/`](Clausifier/README.md).

## Build Prerequisites

Required tools:
- `cmake` (3.16+)
- `ninja`, or any other build tool CMake supports (e.g. `make`)
- `bison` (2.3 or later; both the 2.3 shipped with macOS and 3.x work)
- `flex`
- `gengetopt`
- Boost (>= 1.75, headers required; only `boost::pool` is used). CMake will try
  config packages first and fall back to the built-in FindBoost module.
- C/C++ compiler (AppleClang, GCC, or Clang) supporting `-std=c++23` (GCC 11+)

On Rocky Linux / RHEL 9 (`ninja-build` is in the CRB repository and
`gengetopt` in EPEL):
```sh
sudo dnf install gcc-c++ cmake ninja-build bison flex gengetopt boost-devel
```

To build with `make` instead of Ninja, leave out `-G Ninja` below.

## Build (CMake + Ninja)

Configure once:
```sh
cmake -S . -B build -G Ninja
```

Build Release:
```sh
cmake --build build --target release
```

Build Debug:
```sh
cmake --build build --target debug
```

Build Profile:
```sh
cmake --build build --target profile
```

The binary is written to:
```
bin
```

## Notes

- Program name is read from `PROGNAME` and version from `VERSION`.
- The build generates parser and scanner sources from:
  - `src/builder/trp/parse.y` (bison)
  - `src/builder/trp/scan.fl` (flex)
- Command-line options are generated from:
  - `src/getopt/genoptions.ggo` (gengetopt)

## Optional Configuration

If you need an extra include directory (legacy build used `/users/loco/konev/include`), configure with:
```sh
cmake -S . -B build -G Ninja -DTRP_EXTRA_INCLUDE_DIR=/path/to/include
```

On macOS, you can optionally point CMake at a specific SDK:
```sh
cmake -S . -B build -G Ninja -DTRP_OSX_SYSROOT=/path/to/MacOSX.sdk
```

If you leave `TRP_OSX_SYSROOT` empty on macOS, CMake will auto-detect the SDK
via `xcrun` when available.
