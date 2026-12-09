#!/usr/bin/env bash
# Trauma Center: Second Opinion - build and play the game on Linux and macOS.
#
# The package has no game code in it. This script makes the game on your computer from your own
# disc, the way packaging/windows/play.ps1 does on Windows (read that one too: the steps are the
# same): the translator turns your main.dol into C++, the compiler builds it with WiiCompiled's
# runtime, and the game lands in Game/USA or Game/Europe with its settings in UserData/Config.toml.
# The next time only what changed is built. Both discs can be kept: each is extracted to its own
# folder and built in its own, and UserData/discs.txt remembers them and the one that plays.
#
# El paquete no trae código del juego. Este script hace el juego en tu computadora desde tu disco,
# como play.ps1 en Windows: traduce tu main.dol a C++, lo compila con el runtime de WiiCompiled y deja
# el juego en Game/USA o Game/Europe, con su configuración en UserData/Config.toml.
#
#   ./play.sh                      play the disc chosen before (asks for one the first time)
#   ./play.sh <disc image>         play this disc (.rvz, .iso, .wbfs, .wia, .ciso, .gcz) or extracted folder
#   ./play.sh --id RKDP01          play the disc of this game ID that was chosen before
#   ./play.sh --rebuild            translate and compile again even if nothing changed
#   ./play.sh --no-start           build the game but do not start it
#
# For RecompLauncher (docs/RECOMPLAUNCHER.md), without asking anything:
#   ./play.sh --prepare --game=<disc image>   builds the game, printing "progress <0-1> <text>" lines
#   ./play.sh --prepare                       the same for the disc chosen before (after an update)
#   ./play.sh --play                          starts the built game and waits until it closes
#
# Written for the bash that comes with macOS (3.2), so no newer bash features are used.

set -euo pipefail

root=$(cd "$(dirname "$0")" && pwd -P)
toolkit=$root/Toolkit
workspace=$root/BuildWorkspace
games=$root/Game
user_data=$root/UserData
# Everything this prints, the build tools' lines too, also goes to UserData/Logs/prepare.log until the
# next time: when preparing fails, that file says why. The game's own log is another file.
mkdir -p "$user_data/Logs"
exec > >(tee "$user_data/Logs/prepare.log") 2>&1
disc_list=$user_data/discs.txt
extracted=$root/Disc
prepared_mark=$games/prepared.txt

system=$(uname -s)
case "$system" in
    Linux|Darwin) ;;
    *) echo "error: this script is for Linux and macOS; on Windows use play.cmd" >&2; exit 1 ;;
esac

# ------------------------------------------------------------------ the options

disc_arg=""
chosen_id=""
rebuild=0
no_start=0
prepare=0
play_only=0
check_package=0
while [ $# -gt 0 ]; do
    case "$1" in
        --game=*) disc_arg=${1#--game=} ;;
        --game) disc_arg=${2:-}; shift ;;
        --id=*) chosen_id=${1#--id=} ;;
        --id) chosen_id=${2:-}; shift ;;
        --rebuild) rebuild=1 ;;
        --no-start) no_start=1 ;;
        --prepare) prepare=1; no_start=1 ;;
        --play) play_only=1 ;;
        --check-package) check_package=1 ;;  # for the package workflows; see check_package below
        -h|--help) sed -n '2,30p' "$0"; exit 0 ;;
        -*) echo "error: unknown option $1 (see ./play.sh --help)" >&2; exit 1 ;;
        *) disc_arg=$1 ;;
    esac
    shift
done

# ------------------------------------------------------------------ messages

step() {
    # A step of the build, in English and in Spanish.
    printf '\n== %s\n   %s\n' "$1" "$2"
}

progress() {
    # For RecompLauncher's setup screen: "progress <0 to 1> <text>". Only with --prepare.
    if [ "$prepare" = 1 ]; then printf 'progress %s %s\n' "$1" "$2"; fi
}

fail() {
    # Stops with one line saying why, which RecompLauncher shows the player.
    printf 'error: %s\n' "$*"
    exit 1
}

wrong_disc() {
    # The disc the player gave is not this game: RecompLauncher asks for it again.
    if [ "$prepare" = 1 ]; then printf 'wrong-input game %s\n' "$*"; fi
    fail "$*"
}

# ------------------------------------------------------------------ the discs

# The discs the package builds, as play.ps1 has them: game ID, folder name in Game/, translation
# project, and the column of the runtime's address table the translation is made for.
disc_name() {
    case "$1" in RKDEEB) echo USA ;; RKDP01) echo Europe ;; *) echo "" ;; esac
}
disc_project() {
    case "$1" in RKDEEB) echo projects/trauma-center-so ;; RKDP01) echo projects/trauma-center-so-europe ;; esac
}
disc_region() {
    case "$1" in RKDEEB) echo 3 ;; RKDP01) echo 4 ;; esac
}

find_disc_root() {
    # The folder itself, or the DATA folder inside it: Dolphin writes a Wii disc both ways.
    local candidate
    for candidate in "$1" "$1/DATA"; do
        if [ -f "$candidate/sys/main.dol" ] && [ -f "$candidate/sys/fst.bin" ] && [ -d "$candidate/files" ]; then
            (cd "$candidate" && pwd -P)
            return 0
        fi
    done
    return 1
}

read_disc_id() {
    # The game ID: the first six bytes of sys/boot.bin.
    if [ -f "$1/sys/boot.bin" ]; then head -c 6 "$1/sys/boot.bin"; fi
}

# UserData/discs.txt: "current = <game ID>" and "<game ID> = <disc>" lines, the same file the
# Windows package writes.
list_get() {
    [ -f "$disc_list" ] || return 0
    sed -n "s/^$1 = //p" "$disc_list" | tail -n 1
}

list_set() {
    # list_set <key> <value>: keeps the other lines.
    mkdir -p "$user_data"
    local temporary=$disc_list.new
    {
        echo "# The discs this package knows and the one that plays (play.sh and play.ps1 write it)."
        echo "# Los discos que conoce el paquete y el que se juega (los escriben play.sh y play.ps1)."
        local key
        for key in current RKDEEB RKDP01; do
            if [ "$key" = "$1" ]; then
                echo "$key = $2"
            elif [ -n "$(list_get "$key")" ]; then
                echo "$key = $(list_get "$key")"
            fi
        done
    } > "$temporary"
    mv "$temporary" "$disc_list"
}

file_signature() {
    # Which image a folder was extracted from: its path, size and date.
    local size modified
    if [ "$system" = Darwin ]; then
        size=$(stat -f %z "$1"); modified=$(stat -f %m "$1")
    else
        size=$(stat -c %s "$1"); modified=$(stat -c %Y "$1")
    fi
    printf '%s|%s|%s\n' "$1" "$size" "$modified"
}

expand_disc_image() {
    # Extracts the image's data partition once, to Disc/<game ID>/DATA, and leaves that folder in
    # $expanded. extracted-from.txt next to it says which image it came from, so the same image is not
    # extracted again; a half-finished extraction has no record and is done again.
    local image=$1 source id record
    source=$(file_signature "$image")
    for id in RKDEEB RKDP01; do
        record=$extracted/$id/extracted-from.txt
        if [ -f "$record" ] && [ "$(cat "$record")" = "$source" ] && find_disc_root "$extracted/$id/DATA" > /dev/null; then
            expanded=$extracted/$id/DATA
            return 0
        fi
    done
    step 'Extracting the disc image (once; a few minutes)' 'Extrayendo la imagen del disco (una sola vez; unos minutos)'
    progress 0.01 'Extracting the disc image'
    # Into Disc/new first: the game ID is only known once the disc is out.
    rm -rf "$extracted/new"
    mkdir -p "$extracted/new"
    "$toolkit/nodtool" extract "$image" "$extracted/new/DATA" -q || fail "the disc image could not be extracted: $image"
    local new_root new_id=""
    if new_root=$(find_disc_root "$extracted/new/DATA"); then new_id=$(read_disc_id "$new_root"); fi
    if [ -z "$(disc_name "$new_id")" ]; then
        rm -rf "$extracted/new"
        wrong_disc "This disc is ${new_id:-not a Wii disc}; the package is for Trauma Center: Second Opinion, USA (RKDEEB) or Europe (RKDP01). / Este disco es ${new_id:-otro}; el paquete es para RKDEEB (EE. UU.) o RKDP01 (Europa)."
    fi
    echo "$source" > "$extracted/new/extracted-from.txt"
    rm -rf "${extracted:?}/$new_id"
    mv "$extracted/new" "$extracted/$new_id"
    expanded=$extracted/$new_id/DATA
}

choose_disc_image() {
    # Asks for the disc image: a file window when there is one, otherwise the terminal.
    local prompt='Trauma Center: Second Opinion (RKDEEB or RKDP01) - disc image / imagen del disco'
    if [ "$system" = Darwin ]; then
        osascript -e "POSIX path of (choose file with prompt \"$prompt\")" 2> /dev/null && return 0
    elif command -v zenity > /dev/null 2>&1 && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
        zenity --file-selection --title="$prompt" 2> /dev/null && return 0
    elif command -v kdialog > /dev/null 2>&1 && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
        kdialog --getopenfilename "$HOME" 'Wii disc images (*.rvz *.iso *.wbfs *.wia *.ciso *.gcz)' --title "$prompt" 2> /dev/null && return 0
    fi
    if [ -t 0 ]; then
        printf '%s\nDrag the file here (or type its path) and press Enter / Arrastra el archivo aquí y presiona Enter:\n> ' "$prompt" >&2
        local answer
        IFS= read -r answer
        # A dragged file comes in quotes, or with its spaces escaped.
        answer=${answer%\'}; answer=${answer#\'}; answer=${answer%\"}; answer=${answer#\"}
        answer=$(printf '%s' "$answer" | sed 's/\\ / /g; s/[[:space:]]*$//')
        [ -n "$answer" ] && { echo "$answer"; return 0; }
    fi
    return 1
}

# ------------------------------------------------------------------ the package's programs

if [ "$system" = Darwin ] && xattr -p com.apple.quarantine "$toolkit/nodtool" > /dev/null 2>&1; then
    # Files unzipped from a download carry Apple's quarantine mark, and macOS refuses to start an
    # unsigned program that has it, like this package's translator. They are the package's own, so
    # the mark comes off them, once.
    echo "Letting macOS run the package's programs / Permitiendo que macOS abra los programas del paquete"
    xattr -dr com.apple.quarantine "$root" 2> /dev/null || true
fi

# The translator is a .NET program: invariant globalization, so it runs without the system's ICU.
export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1

game_folder() { echo "$games/$(disc_name "$1")"; }
game_exe() {
    if [ "$system" = Darwin ]; then
        echo "$games/$(disc_name "$1").app/Contents/MacOS/WiiCompiled"
    else
        echo "$(game_folder "$1")/TraumaCenterSO"
    fi
}
built_from_file() {
    if [ "$system" = Darwin ]; then echo "$games/$(disc_name "$1").built-from.txt"; else echo "$(game_folder "$1")/built-from.txt"; fi
}

start_game() {
    # The game runs in the foreground, so whoever started this script (a terminal, RecompLauncher)
    # sees it end when the game closes.
    local exe
    exe=$(game_exe "$1")
    cd "$(dirname "$exe")"
    exec "$exe"
}

# --play: the prepared game, straight away. Nothing prepared yet: build it first, as without --play.
if [ "$play_only" = 1 ]; then
    current=$(list_get current)
    if [ -n "$current" ] && [ -x "$(game_exe "$current")" ] && [ -f "$(built_from_file "$current")" ]; then
        start_game "$current"
    fi
fi

# ------------------------------------------------------------------ the tools

cpu_count() {
    if [ "$system" = Darwin ]; then sysctl -n hw.ncpu; else nproc; fi
}
memory_gib() {
    local bytes
    if [ "$system" = Darwin ]; then bytes=$(sysctl -n hw.memsize); else bytes=$(( $(awk '/^MemTotal:/ {print $2}' /proc/meminfo) * 1024 )); fi
    echo $(( bytes / 1024 / 1024 / 1024 ))
}

translator=$toolkit/Translator/Translator.Cli
if [ "$system" = Darwin ]; then
    cmake=$toolkit/cmake/bin/cmake
    ninja=$toolkit/ninja
else
    toolchain=$toolkit/toolchain
    cmake=$toolchain/bin/cmake
    ninja=$toolchain/bin/ninja
fi

check_compiler() {
    if [ "$system" = Darwin ]; then
        # Apple's compiler, from the Xcode Command Line Tools (free, installed once).
        if ! sdk=$(xcrun --show-sdk-path 2> /dev/null) || [ ! -d "$sdk" ]; then
            xcode-select --install 2> /dev/null || true
            fail "the Xcode Command Line Tools are needed to build the game: install them (a window should have opened, or run: xcode-select --install), then run this again. / Hacen falta las Command Line Tools de Xcode: instálalas y vuelve a correr esto."
        fi
        cc=$(xcrun -f clang)
        cxx=$(xcrun -f clang++)
    else
        # The package's own clang, which still needs the system's C and C++ development files
        # (glibc's startup files and libstdc++'s headers).
        cc=$toolchain/bin/clang
        cxx=$toolchain/bin/clang++
        local probe
        probe=$(mktemp -d)
        printf '#include <vector>\nint main() { std::vector<int> v{1}; return v.front() - 1; }\n' > "$probe/probe.cpp"
        if ! "$cxx" -fuse-ld=lld "$probe/probe.cpp" -o "$probe/probe" > "$probe/error" 2>&1; then
            cat "$probe/error"
            rm -rf "$probe"
            fail "the compiler cannot link a test program: install your system's C and C++ development packages (Debian, Ubuntu: sudo apt install build-essential; Fedora: sudo dnf install gcc-c++ glibc-devel; Arch, SteamOS: sudo pacman -S base-devel), then run this again. / Instala los paquetes de desarrollo de C y C++ de tu sistema y vuelve a correr esto."
        fi
        rm -rf "$probe"
    fi
}

configure_arguments() {
    # configure_arguments <build folder>: what CMake is told, the same as WiiCompiled's own scripts
    # (Launcher/local-build.sh on Linux, Launcher/local-build-macos.command on macOS).
    local build=$1
    printf '%s\n' -S "$workspace/runtime" -B "$build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
        "-DCMAKE_C_COMPILER=$cc" "-DCMAKE_CXX_COMPILER=$cxx" "-DCMAKE_MAKE_PROGRAM=$ninja" \
        "-DMKW_TRANSLATED_COMPILE_JOBS=$translated_jobs"
    if [ "$system" = Darwin ]; then
        # aurora is compiled here from the sources the package brings (BuildWorkspace/Dependencies,
        # fetched when the package was made), so nothing is downloaded.
        local architecture dependency name
        architecture=$(uname -m)
        # aurora's threads (lib/thread.hpp) are std::jthread with std::stop_token, which Apple's
        # libc++ keeps behind its experimental switch. Both are only headers there (they use the
        # atomic waits of macOS 11 and newer), so turning the switch on is all they need.
        printf '%s\n' "-DCMAKE_OSX_ARCHITECTURES=$architecture" -DCMAKE_OSX_DEPLOYMENT_TARGET=12.0 \
            "-DCMAKE_OSX_SYSROOT=$(xcrun --show-sdk-path)" -DAURORA_SDL3_PROVIDER=vendor \
            -DCMAKE_CXX_FLAGS=-D_LIBCPP_ENABLE_EXPERIMENTAL \
            "-DMKW_X86_CPU_PROFILE=$cpu_profile" -DFETCHCONTENT_FULLY_DISCONNECTED=ON
        for dependency in "$workspace/Dependencies"/*; do
            [ -d "$dependency" ] || continue
            # FetchContent's name for a source folder: its name in capitals (abseil-cpp -> ABSEIL-CPP).
            name=$(basename "$dependency" | tr '[:lower:]' '[:upper:]')
            printf '%s\n' "-DFETCHCONTENT_SOURCE_DIR_$name=$dependency"
        done
    else
        # aurora comes precompiled (BuildWorkspace/native-prebuilt, made with this same compiler).
        local bin=$toolchain/bin
        printf '%s\n' "-DMKW_X86_CPU_PROFILE=$cpu_profile" "-DMKW_NATIVE_PREBUILT_DIR=$workspace/native-prebuilt" \
            -DCMAKE_EXE_LINKER_FLAGS=-fuse-ld=lld "-DCMAKE_ASM_COMPILER=$cc" "-DCMAKE_LINKER=$bin/ld.lld" \
            "-DCMAKE_AR=$bin/llvm-ar" "-DCMAKE_C_COMPILER_AR=$bin/llvm-ar" "-DCMAKE_CXX_COMPILER_AR=$bin/llvm-ar" \
            "-DCMAKE_ASM_COMPILER_AR=$bin/llvm-ar" "-DCMAKE_RANLIB=$bin/llvm-ranlib" \
            "-DCMAKE_C_COMPILER_RANLIB=$bin/llvm-ranlib" "-DCMAKE_CXX_COMPILER_RANLIB=$bin/llvm-ranlib" \
            "-DCMAKE_ASM_COMPILER_RANLIB=$bin/llvm-ranlib"
    fi
}

run_configure() {
    # run_configure <build folder> [more CMake arguments...]
    local build=$1 arguments=() line
    shift
    while IFS= read -r line; do arguments+=("$line"); done < <(configure_arguments "$build")
    "$cmake" "${arguments[@]}" "$@"
}

# The same three knobs as WiiCompiled's scripts: a translated file takes about half a GB in clang, so
# the compile jobs are capped by memory as well as by processors.
cpus=$(cpu_count)
memory=$(memory_gib)
translator_threads=$(( cpus < 16 ? cpus : 16 ))
translated_jobs=$(( (memory - 2) * 2 ))
[ "$translated_jobs" -gt "$cpus" ] && translated_jobs=$cpus
[ "$translated_jobs" -lt 1 ] && translated_jobs=1
global_jobs=$(( translated_jobs > cpus ? translated_jobs : cpus ))

cpu_profile=v3
pick_cpu_profile() {
    # x86-64-v3 (AVX2) when this processor has it, v2 otherwise. ARM processors ignore it.
    if [ "$(uname -m)" = x86_64 ]; then
        local macros macro
        macros=$("$cc" -march=native -dM -E -x c /dev/null 2> /dev/null || true)
        for macro in __AVX__ __AVX2__ __BMI__ __BMI2__ __F16C__ __FMA__ __LZCNT__ __MOVBE__; do
            if ! printf '%s\n' "$macros" | grep -q "^#define $macro "; then cpu_profile=v2; return; fi
        done
    fi
}

# --check-package: for the package workflows. Configures the runtime from the package as a player's
# computer would, without a game (no translated code), and on macOS compiles aurora, its dependencies
# and the runtime, so a package that cannot build is caught before anyone downloads it.
if [ "$check_package" = 1 ]; then
    check_compiler
    pick_cpu_profile
    check_build=$(mktemp -d)/build
    run_configure "$check_build" -DMKW_BUILD_PRODUCTS=OFF
    if [ "$system" = Darwin ]; then
        # -k 0: Ninja goes on past a failure, so one check shows every file that does not compile.
        "$cmake" --build "$check_build" --parallel "$global_jobs" --target mkw_macos_native_compile \
            aurora_core aurora_gx aurora_vi aurora_pad aurora_si aurora_mtx -- -k 0
    fi
    rm -rf "$(dirname "$check_build")"
    echo "The package configures on this computer. / El paquete se configura en esta computadora."
    exit 0
fi

# ------------------------------------------------------------------ new versions

# "0.1.10" is newer than "0.1.9": each part as a number.
version_newer() {
    awk -v a="$1" -v b="$2" 'BEGIN { n = split(a, x, "."); m = split(b, y, "."); k = n > m ? n : m
        for (i = 1; i <= k; i++) if ((x[i] + 0) != (y[i] + 0)) exit !((x[i] + 0) > (y[i] + 0)); exit 1 }'
}

# In a terminal, play.sh says when a newer version is out on GitHub (on Windows the launcher offers
# to update; here the new package is unpacked over this folder). Not under RecompLauncher, which
# updates the game itself, and not with "check_updates = false" under [launcher] in Config.toml.
# Without internet nothing is said.
tell_about_new_version() {
    local here latest
    { [ -t 1 ] && [ -z "${RECOMPLAUNCHER:-}" ] && command -v curl > /dev/null 2>&1; } || return 0
    if grep -q '^[[:space:]]*check_updates[[:space:]]*=[[:space:]]*false' "$user_data/Config.toml" 2> /dev/null; then return 0; fi
    here=$(sed 's/^v//' "$root/version.txt" 2> /dev/null | tr -d '[:space:]') || return 0
    case "$here" in '' | *[!0-9.]*) return 0 ;; esac
    latest=$(curl -fsSL --max-time 4 -H 'Accept: application/vnd.github+json' \
        https://api.github.com/repos/RodoLy/TraumaCenterSORecomp/releases/latest 2> /dev/null |
        grep -o '"tag_name"[[:space:]]*:[[:space:]]*"v\{0,1\}[0-9.]*"' | head -n 1 | sed 's/.*"v\{0,1\}\([0-9.]*\)"$/\1/') || return 0
    if [ -n "$latest" ] && version_newer "$latest" "$here"; then
        printf '\nv%s is out (this is v%s): https://github.com/RodoLy/TraumaCenterSORecomp/releases/latest\n' "$latest" "$here"
        printf 'To update, unpack the new package over this folder; UserData stays.\n'
        printf 'Ya salió la v%s (esta es la v%s). Para actualizar, desempaca el paquete nuevo encima de esta carpeta; UserData se queda.\n\n' "$latest" "$here"
    fi
}

if [ "$prepare" = 0 ] && [ "$play_only" = 0 ]; then tell_about_new_version; fi

# ------------------------------------------------------------------ the disc

mkdir -p "$user_data"
[ "$prepare" = 1 ] && rm -f "$prepared_mark"
progress 0 'Checking the game'

if [ -n "$chosen_id" ] && [ -z "$(disc_name "$chosen_id")" ]; then fail "--id is RKDEEB or RKDP01. / --id es RKDEEB o RKDP01."; fi
remembered_id=""
if [ -z "$disc_arg" ] && [ -n "$chosen_id" ]; then
    disc_arg=$(list_get "$chosen_id")
    [ -n "$disc_arg" ] || fail "No $chosen_id disc was chosen yet. / Todavía no se eligió un disco $chosen_id."
    remembered_id=$chosen_id
fi
if [ -z "$disc_arg" ] && [ -n "$(list_get current)" ]; then
    remembered_id=$(list_get current)
    disc_arg=$(list_get "$remembered_id")
fi
# A remembered disc image that was deleted or moved after it was extracted: its extraction in
# Disc/<ID> is all the build needs. RecompLauncher counts on it to build again after an update.
if [ -n "$disc_arg" ] && [ -n "$remembered_id" ] && [ ! -e "$disc_arg" ]; then
    if kept=$(find_disc_root "$extracted/$remembered_id/DATA"); then disc_arg=$kept; fi
fi
if [ -z "$disc_arg" ]; then
    if [ "$prepare" = 1 ]; then wrong_disc "Choose your disc image of Trauma Center: Second Opinion, USA or Europe."; fi
    disc_arg=$(choose_disc_image) || fail "No disc image was chosen. / No se eligió la imagen del disco."
fi
[ -e "$disc_arg" ] || wrong_disc "$disc_arg does not exist. / $disc_arg no existe."
disc_arg=$(cd "$(dirname "$disc_arg")" && pwd -P)/$(basename "$disc_arg")

if [ -f "$disc_arg" ]; then
    expand_disc_image "$disc_arg"
    disc_root=$(find_disc_root "$expanded") || fail "the extracted disc has no sys/main.dol"
elif ! disc_root=$(find_disc_root "$disc_arg"); then
    wrong_disc "$disc_arg is not a disc image nor a folder with sys/main.dol, sys/fst.bin and files/. / $disc_arg no es una imagen de disco ni una carpeta extraída."
fi
game_id=$(read_disc_id "$disc_root")
[ -n "$game_id" ] || game_id=RKDEEB  # a folder without sys/boot.bin: the USA disc, as on Windows
if [ -z "$(disc_name "$game_id")" ]; then
    wrong_disc "This disc is $game_id; the package is for Trauma Center: Second Opinion, USA (RKDEEB) or Europe (RKDP01). / Este disco es $game_id; el paquete es para RKDEEB (EE. UU.) o RKDP01 (Europa)."
fi
list_set "$game_id" "$disc_arg"
list_set current "$game_id"
name=$(disc_name "$game_id")
project_folder=$(disc_project "$game_id")
project=$project_folder/recomp.yml
main_dol=$disc_root/sys/main.dol
echo "Disc / Disco: $disc_root ($game_id, $name)"

# The game in Game/<disc> is current when it was built from this main.dol by this package (build.txt,
# the commit the package was made from). Then there is nothing to do but start it.
sha256() {
    if command -v sha256sum > /dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi
}
dol_sha=$(sha256 "$main_dol")
package_id=dev
[ -f "$root/build.txt" ] && package_id=$(tr -d '[:space:]' < "$root/build.txt")
built_from=$(built_from_file "$game_id")
exe=$(game_exe "$game_id")
game_is_current=0
if [ "$rebuild" = 0 ] && [ -x "$exe" ] && [ -f "$built_from" ] && [ "$(cat "$built_from")" = "$dol_sha $package_id" ]; then
    game_is_current=1
fi

# ------------------------------------------------------------------ the build

build_progress() {
    # Passes the build's lines through and, with --prepare, turns them into progress: translating
    # 0.1-0.2, compiling 0.2-0.98 from Ninja's "[done/total]" lines.
    local line done_count total last=0 now
    while IFS= read -r line; do
        printf '%s\n' "$line"
        case "$line" in
            \[*/*\]*)
                done_count=${line#\[}; done_count=${done_count%%/*}
                total=${line#*/}; total=${total%%\]*}
                case "$done_count$total" in *[!0-9]*) continue ;; esac
                [ "$total" -gt 0 ] || continue
                now=$(( 200 + 780 * done_count / total ))
                if [ $(( now - last )) -ge 10 ]; then
                    last=$now
                    progress "$(printf '0.%03d' "$now")" 'Compiling the game'
                fi
                ;;
        esac
    done
}

if [ "$game_is_current" = 1 ]; then
    step "The game for this disc is current ($name)" "El juego de este disco está al día ($name)"
else
    check_compiler
    pick_cpu_profile
    for required in "$translator" "$cmake" "$ninja" "$toolkit/nodtool"; do
        [ -x "$required" ] || fail "a package file is missing or cannot run: $required. Unpack the package again. / Falta un archivo del paquete; descomprímelo otra vez."
    done

    generated=$workspace/generated
    functions=$generated/functions
    metadata=$generated/base_translation_metadata.json
    sources=$generated/base_translation_sources.bin
    shards=$generated/build_shards
    build=$workspace/native-build
    stamp=$generated/translated-from.txt
    # What another version of the package translated and compiled is not built on: an update
    # unpacked over the folder leaves them behind, and building on top of them failed ("Compiling
    # failed" after updating, while a new folder with the same UserData built fine). So a
    # translation and build made by another package (build.txt) start from nothing, as in a new
    # folder, once per version. The extracted disc and UserData stay.
    made_by=$workspace/built-by-package.txt
    if { [ -e "$build" ] || [ -e "$generated" ]; } && { [ ! -f "$made_by" ] || [ "$(tr -d '[:space:]' < "$made_by")" != "$package_id" ]; }; then
        echo "Another version built this before; starting the build from the beginning / Otra versión compiló esto antes; la compilación empieza de cero"
        rm -rf "$build" "$generated"
    fi
    printf '%s\n' "$package_id" > "$made_by"
    # Files dated in the future are brought back to now: a zip keeps each file's time without its time
    # zone (the macOS package is zipped on UTC), and Ninja, finding CMake's inputs newer than the
    # build.ninja it just wrote, would run CMake again and again until "manifest 'build.ninja' still
    # dirty after 100 tries".
    now_mark=$(mktemp)
    find "$workspace" -type f -newer "$now_mark" -exec touch {} + 2>/dev/null || true
    rm -f "$now_mark"
    # The stamp names the main.dol the translation came from and where the package is, so a new disc
    # or a moved package translates again.
    wanted_stamp="$dol_sha $workspace"

    cd "$workspace"
    # The project names its main.dol through RECOMP_<game ID>_DOL.
    export "RECOMP_${game_id}_DOL=$main_dol"

    translated=0
    if [ -f "$shards/shards.cmake" ] && [ -f "$stamp" ] && [ "$(cat "$stamp")" = "$wanted_stamp" ]; then
        translated=1
        # The project (recomp.yml, MAP.txt, the natives' addresses) decides what is translated.
        if [ -n "$(find "$workspace/$project_folder" -type f -newer "$stamp" -print -quit)" ]; then
            echo "Project changed; translating again / El proyecto cambió; se traduce otra vez"
            translated=0
        fi
    fi
    if [ "$rebuild" = 1 ] || [ "$translated" = 0 ]; then
        step 'Translating your main.dol into C++' 'Traduciendo tu main.dol a C++'
        progress 0.1 'Translating the game'
        rm -f "$stamp"
        mkdir -p "$generated"
        "$translator" translate-recursive 0x80006124 --project "$project" \
            --outdir "$functions" --output-metadata "$metadata" \
            --production-source-bundle "$sources" --no-function-files --prune-stale \
            --threads "$translator_threads" || fail "the game could not be translated"
        "$translator" generate-data-init --project "$project" || fail "the game data initializer could not be written"
        "$translator" emit-build-shards --project "$project" --base-metadata "$metadata" \
            --base-functions-dir "$functions" --native-source-dir "$workspace/$project_folder/native" \
            --out "$shards" || fail "the build shards could not be prepared"
        echo "$wanted_stamp" > "$stamp"
    else
        step 'The translation is current' 'La traducción está al día'
    fi
    if ! grep -q "MKW_TRANSLATED_GUEST_REGION $(disc_region "$game_id")" "$shards/shards.cmake"; then
        fail "the translation was not made for this disc; the translator patch is missing"
    fi

    [ "$rebuild" = 1 ] && rm -rf "$build"
    cache=$build/CMakeCache.txt
    if [ -f "$cache" ]; then
        # A build folder from where the package was before it moved cannot be used: start it again.
        configured_home=$(sed -n 's/^CMAKE_HOME_DIRECTORY:INTERNAL=//p' "$cache")
        if [ "$configured_home" != "$workspace/runtime" ]; then
            echo "The package moved; building from the start / El paquete se movió; se compila desde el principio"
            rm -rf "$build"
        # A runtime or aurora file newer than the last configuration (a fix copied into
        # BuildWorkspace) configures again; what was compiled is kept.
        elif [ -n "$(find "$workspace/runtime" "$workspace/aurora-main/lib" "$workspace/aurora-main/include" -type f -newer "$cache" -print -quit)" ]; then
            echo "Sources changed; configuring again / Cambió el código; se configura otra vez"
            rm -f "$cache"
        fi
    fi
    # A configuration that stopped part way wrote CMakeCache.txt but not build.ninja: it is not one,
    # and building on it can only fail on every retry, so it configures again.
    if [ -f "$cache" ] && [ ! -f "$build/build.ninja" ]; then
        echo "The last configuration did not finish; configuring again / La configuración anterior no terminó; se configura otra vez"
        rm -f "$cache"
    fi
    if [ ! -f "$build/CMakeCache.txt" ]; then
        step 'Configuring the build' 'Configurando la compilación'
        progress 0.2 'Compiling the game'
        # A configuration that fails leaves no cache behind, so the next try starts clean; a passing
        # hiccup (a test program still held by another process) gets two more tries.
        for try in 1 2 3; do
            if run_configure "$build"; then
                break
            fi
            rm -rf "$cache" "$build/CMakeFiles/CMakeScratch"
            [ "$try" -eq 3 ] && fail "the build could not be configured"
            echo "Configuring stopped; trying again in a moment / La configuración se detuvo; se intenta otra vez en un momento"
            sleep 5
        done
    fi

    step 'Compiling (the first time takes a while)' 'Compilando (la primera vez tarda un rato)'
    progress 0.2 'Compiling the game'
    "$cmake" --build "$build" --target WiiCompiled --parallel "$global_jobs" 2>&1 | build_progress || fail "the game could not be compiled"
    # Ninja keeps what earlier builds made even once it is no longer part of the game (the pieces of
    # the other disc's translation, or of an older version), and the folder grew with every update.
    # cleandead deletes only those; a failure here costs space, not the game.
    "$ninja" -C "$build" -t cleandead > /dev/null 2>&1 || true

    step "Copying the game to Game/$name" "Copiando el juego a Game/$name"
    progress 0.98 'Copying the game'
    rm -f "$built_from"
    if [ "$system" = Darwin ]; then
        # A macOS app, Game/<disc>.app, made by WiiCompiled's own publish-app.command (it brings the
        # libraries along and signs the app for this Mac). Named for the game, with the game's icon.
        app=$games/$name.app
        staging=$(mktemp -d)
        bash "$workspace/Launcher/macos/publish-app.command" --build-dir "$build" --product WiiCompiled \
            --output-dir "$staging" --architecture "$(uname -m)" --minimum-system-version 12.0 || fail "the game app could not be made"
        plist=$staging/WiiCompiled.app/Contents/Info.plist
        /usr/libexec/PlistBuddy -c "Set :CFBundleName Trauma Center" -c "Set :CFBundleIdentifier io.github.rodoly.tcso.$game_id" "$plist"
        /usr/libexec/PlistBuddy -c "Add :CFBundleDisplayName string Trauma Center: Second Opinion" "$plist" 2> /dev/null || true
        codesign --force --deep --sign - "$staging/WiiCompiled.app" > /dev/null 2>&1 || fail "the game app could not be signed"
        mkdir -p "$games"
        rm -rf "$app"
        mv "$staging/WiiCompiled.app" "$app"
        rm -rf "$staging"
    else
        folder=$(game_folder "$game_id")
        mkdir -p "$folder"
        cp -f "$build/WiiCompiled" "$folder/TraumaCenterSO"
        # The same files WiiCompiled's local-build.sh puts next to the game.
        for asset in dsp_coef.bin initial_pipeline_cache.db cacert.pem; do
            if [ -f "$build/$asset" ]; then cp -f "$build/$asset" "$folder/"; fi
        done
        for asset in config wii_bootstrap; do
            if [ -d "$build/$asset" ]; then rm -rf "${folder:?}/$asset"; cp -R "$build/$asset" "$folder/"; fi
        done
    fi
    echo "$dol_sha $package_id" > "$built_from"
fi

# ------------------------------------------------------------------ the settings

# portable.txt next to this script makes the runtime keep its settings, saves and logs in UserData/.
# Config.toml says where the extracted disc is ([paths] dvd_root).
config=$user_data/Config.toml
# The line goes to awk through the environment: awk -v would undo the backslashes.
toml_path=$(printf '%s' "$disc_root" | sed 's/\\/\\\\/g; s/"/\\"/g')
export DVD_ROOT_LINE="dvd_root = \"$toml_path\""
if [ -f "$config" ] && grep -q '^[[:space:]]*dvd_root[[:space:]]*=' "$config"; then
    awk '/^[[:space:]]*dvd_root[[:space:]]*=/ { print ENVIRON["DVD_ROOT_LINE"]; next } { print }' "$config" > "$config.new"
elif [ -f "$config" ] && grep -q '^\[paths\][[:space:]]*$' "$config"; then
    awk '{ print } /^\[paths\][[:space:]]*$/ { print ENVIRON["DVD_ROOT_LINE"] }' "$config" > "$config.new"
else
    { if [ -f "$config" ]; then cat "$config"; echo; fi; printf '[paths]\n%s\n' "$DVD_ROOT_LINE"; } > "$config.new"
fi
mv "$config.new" "$config"

if [ "$prepare" = 1 ]; then
    echo "$game_id" > "$prepared_mark"
    if [ "$game_is_current" = 1 ]; then progress 1 'Already built'; else progress 1 'Ready to play'; fi
fi
printf '\nDone / Listo: %s\n' "$exe"
if [ "$no_start" = 0 ]; then start_game "$game_id"; fi
