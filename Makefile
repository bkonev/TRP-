# Builds TRP++ with CMake.
#
#   make, make release   optimised build           -> bin/trp++
#   make debug           assertions, no optimiser  -> bin/debug/trp++
#   make profile         optimised, for gprof      -> bin/profile/trp++
#   make clean           remove the intermediate files in build/
#
# Each flavour has its own directory, build/<flavour>, so they do not
# interfere. Variables: JOBS (parallel compilations, default: all cores) and
# CMAKE_FLAGS (extra options for CMake, e.g. -DTRP_EXTRA_INCLUDE_DIR=DIR).

CMAKE ?= cmake
CMAKE_FLAGS ?=
JOBS ?= $(shell getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)

.PHONY: all release debug profile clean
# One flavour at a time: each already uses JOBS processes.
.NOTPARALLEL:

all: release

release: BUILD_TYPE = Release
debug:   BUILD_TYPE = Debug
profile: BUILD_TYPE = Profile

# MAKEFLAGS is cleared so that this make's own -j does not limit CMake's.
release debug profile:
	$(CMAKE) -S . -B build/$@ -DCMAKE_BUILD_TYPE=$(BUILD_TYPE) $(CMAKE_FLAGS)
	MAKEFLAGS= $(CMAKE) --build build/$@ --parallel $(JOBS)

clean:
	rm -rf build/release build/debug build/profile
