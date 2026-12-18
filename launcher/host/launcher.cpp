// The launcher program: a window that shows web/index.html (the launcher's page) with Microsoft
// Edge WebView2, which comes with Windows 10 and 11, and does what the page asks. It started as the
// Harvest Moon: Animal Parade port's launcher (same author), made for Trauma Center: Second Opinion
// and its two discs.
//
// What the page asks, and what this program does (see web/launcher.js for the messages):
//   hello          send the page what it shows: the discs, which one plays, the settings
//   chooseDisc     ask for a disc image and prepare it: play.ps1 -NoStart -Disc <image>
//   selectDisc     play the other remembered disc from now on (UserData\discs.txt "current")
//   play           prepare (quick when nothing changed), then start Game\<disc>\TraumaCenterSO.exe
//   prepare, rebuild, cancel
//   setOption      write one setting to UserData\Config.toml (kOptions)
//   resetOptions   every setting back to the original game
//   setKey, setPad, resetControls   the keyboard keys and controller buttons (as in Animal Parade),
//                                   and Trauma Center's motion keys (kMotionKeys)
//   pairWii        look for a Wii Remote in pairing mode and pair it with Windows (PairWiiRemote)
//   openFolder, openLog, setUiLanguage, minimize, drag, exit
//   update         download a newer version with update.ps1, then close so that it can be put in
//                  place (StartUpdate); seenWhatsNew: the new version's notes were shown
// A disc image dropped on the window comes from the page with its message and is taken as the disc
// chosen (DroppedFilePath); on an old WebView2, WebView2 opens it instead and that is caught
// (OnNavigationStarting).
//
// For RecompLauncher it also runs without a window: --prepare --game=<disc image> prepares the game
// and --play starts it (PrepareWithoutWindow).
//
// With "Open the game directly" on ([launcher] skip_launcher in Config.toml), the window stays
// hidden while the game is checked and started; it shows when the game needs preparing, when that
// fails, or when Shift is held as the launcher opens.
//
// Built with the llvm-mingw compiler that comes with the package (see launcher/build.ps1). The
// WebView2 loader is OpenWebView2Loader (third_party), compiled in, so no WebView2Loader.dll is needed.
//
// El programa del launcher: una ventana que muestra la página web/index.html con WebView2 de
// Microsoft Edge (viene con Windows 10 y 11) y hace lo que la página le pide: elegir y cambiar de
// disco, preparar y abrir el juego, guardar las opciones y los controles, y emparejar un Wii Remote.

#ifndef UNICODE
#define UNICODE
#endif
#ifndef _WIN32_WINNT
#define _WIN32_WINNT 0x0A00  // Windows 10: per-monitor DPI
#endif
#include <windows.h>
#include <bluetoothapis.h>
#include <commdlg.h>
#include <shellapi.h>
#include <shlwapi.h>
#include <xinput.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <functional>
#include <map>
#include <memory>
#include <mutex>
#include <optional>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

#include "WebView2.h"
#include "WebView2Loader.h"

namespace fs = std::filesystem;

namespace {

// ---------------------------------------------------------------------------------------------
// Text: the page talks JSON in UTF-16; files are UTF-8.

std::string Utf8(const std::wstring& text) {
    if (text.empty()) return {};
    const int size = WideCharToMultiByte(CP_UTF8, 0, text.data(), static_cast<int>(text.size()), nullptr, 0, nullptr, nullptr);
    std::string out(size, '\0');
    WideCharToMultiByte(CP_UTF8, 0, text.data(), static_cast<int>(text.size()), out.data(), size, nullptr, nullptr);
    return out;
}

std::wstring Wide(const std::string& text, UINT codePage = CP_UTF8) {
    if (text.empty()) return {};
    const int size = MultiByteToWideChar(codePage, 0, text.data(), static_cast<int>(text.size()), nullptr, 0);
    std::wstring out(size, L'\0');
    MultiByteToWideChar(codePage, 0, text.data(), static_cast<int>(text.size()), out.data(), size);
    return out;
}

std::wstring JsonString(const std::wstring& text) {
    std::wstring out = L"\"";
    for (wchar_t c : text) {
        if (c == L'"' || c == L'\\') { out += L'\\'; out += c; }
        else if (c == L'\n') out += L"\\n";
        else if (c == L'\r') {}
        else if (c < 0x20) out += L' ';
        else out += c;
    }
    return out + L"\"";
}

// The page only sends flat objects ({"cmd":"setOption","key":"display","value":"fullscreen"}), so
// this reads one: each key with its value as text (strings without their quotes).
std::map<std::wstring, std::wstring> ParseFlatJson(const std::wstring& json) {
    std::map<std::wstring, std::wstring> fields;
    size_t i = 0;
    auto skipSpace = [&] { while (i < json.size() && iswspace(json[i])) ++i; };
    auto readString = [&] {
        std::wstring s;
        ++i;  // the opening quote
        while (i < json.size() && json[i] != L'"') {
            if (json[i] == L'\\' && i + 1 < json.size()) {
                ++i;
                s += json[i] == L'n' ? L'\n' : json[i];
            } else {
                s += json[i];
            }
            ++i;
        }
        ++i;  // the closing quote
        return s;
    };
    skipSpace();
    if (i < json.size() && json[i] == L'{') ++i;
    while (i < json.size()) {
        skipSpace();
        if (i >= json.size() || json[i] != L'"') break;
        const std::wstring key = readString();
        skipSpace();
        if (i < json.size() && json[i] == L':') ++i;
        skipSpace();
        std::wstring value;
        if (i < json.size() && json[i] == L'"') {
            value = readString();
        } else {
            while (i < json.size() && json[i] != L',' && json[i] != L'}') value += json[i++];
            while (!value.empty() && iswspace(value.back())) value.pop_back();
        }
        fields[key] = value;
        skipSpace();
        if (i < json.size() && json[i] == L',') ++i;
    }
    return fields;
}

std::wstring Trim(std::wstring s) {
    while (!s.empty() && iswspace(s.back())) s.pop_back();
    while (!s.empty() && iswspace(s.front())) s.erase(s.begin());
    return s;
}

// ---------------------------------------------------------------------------------------------
// Where things are: everything is next to this program, in the package folder.

fs::path Root() {
    wchar_t path[MAX_PATH * 4];
    GetModuleFileNameW(nullptr, path, static_cast<DWORD>(std::size(path)));
    return fs::path(path).parent_path();
}

fs::path UserData() { return Root() / L"UserData"; }
fs::path ConfigPath() { return UserData() / L"Config.toml"; }

std::string ReadText(const fs::path& path) {
    std::ifstream file(path, std::ios::binary);
    std::stringstream text;
    text << file.rdbuf();
    std::string s = text.str();
    if (s.rfind("\xEF\xBB\xBF", 0) == 0) s.erase(0, 3);  // a UTF-8 mark, as PowerShell writes it
    return s;
}

void WriteText(const fs::path& path, const std::string& text) {
    std::error_code ignored;
    fs::create_directories(path.parent_path(), ignored);
    std::ofstream(path, std::ios::binary | std::ios::trunc) << text;
}

// ---------------------------------------------------------------------------------------------
// The discs. play.ps1 builds either: each has its game ID, its folder in Game\ and its name.
// UserData\discs.txt, written by play.ps1 and by this program, has "current = <ID>" and one
// "<ID> = <disc image or folder>" line for each disc chosen so far.

struct DiscKind {
    const wchar_t* id;
    const wchar_t* folder;  // in Game\ (play.ps1 $supportedDiscs Name)
};
const DiscKind kDiscs[] = {{L"RKDEEB", L"USA"}, {L"RKDP01", L"Europe"}};

const DiscKind* FindDisc(const std::wstring& id) {
    for (const auto& disc : kDiscs) if (id == disc.id) return &disc;
    return nullptr;
}

fs::path DiscListPath() { return UserData() / L"discs.txt"; }
fs::path GameExe(const DiscKind& disc) { return Root() / L"Game" / disc.folder / L"TraumaCenterSO.exe"; }

struct DiscList {
    std::map<std::wstring, std::wstring> entries;  // "current" and the game IDs

    static DiscList Load() {
        DiscList list;
        std::istringstream text(ReadText(DiscListPath()));
        for (std::string line; std::getline(text, line);) {
            const std::wstring wide = Trim(Wide(line));
            if (wide.empty() || wide[0] == L'#') continue;
            const auto equals = wide.find(L'=');
            if (equals == std::wstring::npos) continue;
            list.entries[Trim(wide.substr(0, equals))] = Trim(wide.substr(equals + 1));
        }
        return list;
    }

    void Save() const {
        std::string text = "# The discs this package knows and the one that plays (play.ps1 and the launcher write it).\r\n"
                           "# Los discos que conoce el paquete y el que se juega (los escriben play.ps1 y el launcher).\r\n";
        if (entries.count(L"current")) text += "current = " + Utf8(entries.at(L"current")) + "\r\n";
        for (const auto& disc : kDiscs) {
            if (entries.count(disc.id)) text += Utf8(disc.id) + " = " + Utf8(entries.at(disc.id)) + "\r\n";
        }
        WriteText(DiscListPath(), text);
    }

    const DiscKind* Current() const {
        const auto found = entries.find(L"current");
        if (found == entries.end() || !entries.count(found->second)) return nullptr;
        return FindDisc(found->second);
    }
};

// The game ID of an extracted disc folder (sys\boot.bin starts with it), or "".
std::wstring DiscIdOf(const fs::path& folder) {
    for (const fs::path& root : {folder, folder / L"DATA"}) {
        std::ifstream boot(root / L"sys" / L"boot.bin", std::ios::binary);
        char id[6] = {};
        if (boot.read(id, 6)) return Wide(std::string(id, 6));
    }
    return {};
}

// Before both discs could be kept there was one, in UserData\disc.txt, extracted to Disc\DATA. Its
// game ID comes from that extraction (or from the folder itself), and it becomes the current disc.
// play.ps1 does the same the next time it runs, and then removes disc.txt.
void ReadOldDisc() {
    if (fs::exists(DiscListPath())) return;
    const std::wstring path = Trim(Wide(ReadText(UserData() / L"disc.txt")));
    if (path.empty()) return;
    std::wstring id = DiscIdOf(Root() / L"Disc");
    if (!FindDisc(id)) id = DiscIdOf(path);
    if (!FindDisc(id)) return;
    DiscList list;
    list.entries[L"current"] = id;
    list.entries[id] = path;
    list.Save();
}

// A disc's game is prepared once play.ps1 has built it and written built-from.txt. Whether it is
// current (the same main.dol, the same package) is play.ps1's to check when it plays.
// Built, and by this package: play.ps1 writes "<main.dol's SHA-256> <build.txt>" to built-from.txt,
// and build.txt (the commit the package was made from) changes with every version. So after an
// update the page says the game is to be prepared again, which play.ps1 then does.
bool IsBuilt(const DiscKind& disc) {
    const fs::path builtFrom = GameExe(disc).parent_path() / L"built-from.txt";
    if (!fs::exists(GameExe(disc)) || !fs::exists(builtFrom)) return false;
    const std::wstring package = Trim(Wide(ReadText(Root() / L"build.txt")));
    if (package.empty()) return true;
    const std::wstring built = Trim(Wide(ReadText(builtFrom)));
    return built.size() > package.size() && built.compare(built.size() - package.size(), package.size(), package) == 0 &&
           built[built.size() - package.size() - 1] == L' ';
}

// ---------------------------------------------------------------------------------------------
// UserData\Config.toml, the game's settings. Only the few lines the launcher changes are touched:
// "key = value" under "[section]"; everything else in the file stays as it is.

struct ConfigFile {
    std::vector<std::string> lines;

    static ConfigFile Load() {
        ConfigFile config;
        std::istringstream text(ReadText(ConfigPath()));
        for (std::string line; std::getline(text, line);) {
            if (!line.empty() && line.back() == '\r') line.pop_back();
            config.lines.push_back(line);
        }
        return config;
    }

    void Save() const {
        std::string text;
        for (const auto& line : lines) text += line + "\r\n";
        WriteText(ConfigPath(), text);
    }

    static std::string Strip(const std::string& s) {
        const auto begin = s.find_first_not_of(" \t");
        const auto end = s.find_last_not_of(" \t");
        return begin == std::string::npos ? std::string() : s.substr(begin, end - begin + 1);
    }

    // The line index of key in section, or -1.
    int Find(const std::string& section, const std::string& key) const {
        std::string current;
        for (size_t i = 0; i < lines.size(); ++i) {
            const std::string line = Strip(lines[i]);
            if (line.size() > 1 && line.front() == '[') { current = line.substr(1, line.find(']') - 1); continue; }
            if (current != section || line.empty() || line[0] == '#') continue;
            const auto equals = line.find('=');
            if (equals != std::string::npos && Strip(line.substr(0, equals)) == key) return static_cast<int>(i);
        }
        return -1;
    }

    std::optional<std::string> Get(const std::string& section, const std::string& key) const {
        const int i = Find(section, key);
        if (i < 0) return std::nullopt;
        std::string value = Strip(lines[i].substr(lines[i].find('=') + 1));
        const auto comment = value.find(" #");
        if (comment != std::string::npos) value = Strip(value.substr(0, comment));
        if (value.size() >= 2 && value.front() == '"' && value.back() == '"') value = value.substr(1, value.size() - 2);
        return value;
    }

    void Set(const std::string& section, const std::string& key, const std::string& value) {
        const std::string line = key + " = " + value;
        const int i = Find(section, key);
        if (i >= 0) { lines[i] = line; return; }
        // A new key goes at the end of its section, or in a new section at the end of the file.
        for (size_t s = 0; s < lines.size(); ++s) {
            if (Strip(lines[s]) != "[" + section + "]") continue;
            size_t end = s + 1;
            while (end < lines.size() && Strip(lines[end]).rfind('[', 0) != 0) ++end;
            while (end > s + 1 && Strip(lines[end - 1]).empty()) --end;
            lines.insert(lines.begin() + end, line);
            return;
        }
        if (!lines.empty() && !Strip(lines.back()).empty()) lines.push_back("");
        lines.push_back("[" + section + "]");
        lines.push_back(line);
    }
};

// Each option on the page and where it lives in Config.toml. "values" pairs each of the page's
// choices with the line's value (as TOML: "true", "\"bars\"", "2.0"); the first pair is the original
// game, which is also what the game does when the line is missing. The runtime reads the same keys
// (WiiCompiled's runtime/include/runtime_config.h); the mods are Trauma Center's own
// (trauma_center_comfort.cpp).
struct Option {
    const char* page;
    const char* section;
    const char* key;
    std::vector<std::pair<const char*, const char*>> values;
};

const std::vector<Option>& Options() {
    static const std::vector<Option> options = {
        {"pause", "controls", "pause_when_unfocused", {{"false", "false"}, {"true", "true"}}},
        {"fastForward", "speed", "hold_to_fast_forward", {{"false", "false"}, {"true", "true"}}},
        {"skipScreens", "mods", "trauma_center_skip_start_screens", {{"false", "false"}, {"true", "true"}}},
        {"skipOpening", "mods", "trauma_center_skip_seen_opening", {{"false", "false"}, {"true", "true"}}},
        {"skipLauncher", "launcher", "skip_launcher", {{"false", "false"}, {"true", "true"}}},
        {"skipStory", "mods", "trauma_center_skip_story_first_time", {{"false", "false"}, {"true", "true"}}},
        {"holdText", "mods", "trauma_center_hold_to_skip_text", {{"false", "false"}, {"true", "true"}}},
        {"toggleText", "mods", "trauma_center_toggle_fast_text", {{"false", "false"}, {"true", "true"}}},
        {"readOn", "mods", "trauma_center_hold_click_to_read_on", {{"false", "false"}, {"true", "true"}}},
        {"operations", "video", "widescreen", {{"original", "false"}, {"wide", "true"}}},
        {"scenes", "video", "drawn_scenes", {{"bars", "\"bars\""}, {"zoom", "\"zoom\""}, {"stretch", "\"stretch\""}}},
        {"resolution", "video", "resolution_multiplier", {{"1", "1.0"}, {"2", "2.0"}, {"3", "3.0"}, {"4", "4.0"}, {"0", "0.0"}}},
        {"display", "video", "display_mode", {{"window", "\"windowed\""}, {"fullscreen", "\"borderless\""}}},
        {"showFps", "video", "show_fps", {{"false", "false"}, {"true", "true"}}},
        {"gameLanguage", "console", "language",
         {{"english", "\"english\""}, {"spanish", "\"spanish\""}, {"french", "\"french\""}, {"german", "\"german\""}, {"italian", "\"italian\""}}},
        {"wiiAutoPair", "controller", "wii_auto_pair", {{"true", "true"}, {"false", "false"}}},
        {"sensorBar", "controller", "wii_sensor_bar", {{"below", "\"below\""}, {"above", "\"above\""}}},
        {"irSensitivity", "controller", "wii_ir_sensitivity", {{"3", "3"}, {"1", "1"}, {"2", "2"}, {"4", "4"}, {"5", "5"}}},
        {"checkUpdates", "launcher", "check_updates", {{"true", "true"}, {"false", "false"}}},
    };
    return options;
}

std::string Unquoted(const std::string& value) {
    return value.size() >= 2 && value.front() == '"' ? value.substr(1, value.size() - 2) : value;
}

// Two TOML values the same: the same text, or the same number (1 and 1.0).
bool SameValue(const std::string& a, const std::string& b) {
    if (a == b) return true;
    char* endA = nullptr;
    char* endB = nullptr;
    const double x = std::strtod(a.c_str(), &endA);
    const double y = std::strtod(b.c_str(), &endB);
    return endA != a.c_str() && *endA == '\0' && endB != b.c_str() && *endB == '\0' && x == y;
}

// The page's choice for an option, from its line in Config.toml.
std::string PageChoice(const Option& option, const ConfigFile& config) {
    const auto found = config.Get(option.section, option.key);
    if (found) {
        for (const auto& [page, toml] : option.values) {
            if (SameValue(*found, Unquoted(toml))) return page;
        }
    }
    return option.values.front().first;
}

// How the game is played: [controls] mode for the mouse and what is next to it, and [controller]
// wii_remotes for a real Wii Remote, which then plays alone (patches/wiicompiled/
// trauma-center-real-wii-remote-plays-alone.patch).
std::string ControlModeChoice(const ConfigFile& config) {
    if (config.Get("controller", "wii_remotes").value_or("false") == "true") return "wii";
    const std::string mode = config.Get("controls", "mode").value_or("mouse");
    if (mode == "mouse_keys") return "keys";
    if (mode == "mouse_controller") return "pad";
    return "mouse";
}

void SetControlMode(ConfigFile& config, const std::string& choice) {
    if (choice == "wii") {
        config.Set("controller", "wii_remotes", "true");
        return;
    }
    config.Set("controller", "wii_remotes", "false");
    config.Set("controls", "mode", choice == "keys" ? "\"mouse_keys\"" : choice == "pad" ? "\"mouse_controller\"" : "\"mouse\"");
}

bool SetOption(const std::string& page, const std::string& value) {
    ConfigFile config = ConfigFile::Load();
    if (page == "controlMode") {
        if (value != "mouse" && value != "keys" && value != "pad" && value != "wii") return false;
        SetControlMode(config, value);
        config.Save();
        return true;
    }
    for (const auto& option : Options()) {
        if (page != option.page) continue;
        for (const auto& [choice, toml] : option.values) {
            if (value != choice) continue;
            config.Set(option.section, option.key, toml);
            config.Save();
            return true;
        }
    }
    return false;
}

// Every option as the original game. The game's language stays: it is the player's, not a change.
void ResetOptions() {
    ConfigFile config = ConfigFile::Load();
    SetControlMode(config, "mouse");
    for (const auto& option : Options()) {
        if (std::string(option.page) == "gameLanguage") continue;
        config.Set(option.section, option.key, option.values.front().second);
    }
    config.Save();
}

// This package's version without the "v" of version.txt: "0.1.2", or "" for a build of no version.
std::string BareVersion() {
    std::string version = Utf8(Trim(Wide(ReadText(Root() / L"version.txt"))));
    if (!version.empty() && version.front() == 'v') version.erase(0, 1);
    return version;
}

// "0.1.2": numbers with dots between them, nothing else (it goes into a download address).
bool IsVersion(const std::string& text) {
    if (text.empty() || text.size() > 20 || !isdigit(static_cast<unsigned char>(text.front())) ||
        !isdigit(static_cast<unsigned char>(text.back())))
        return false;
    bool dot = false;
    for (char c : text) {
        if (c == '.') {
            if (dot) return false;
            dot = true;
        } else if (isdigit(static_cast<unsigned char>(c))) {
            dot = false;
        } else {
            return false;
        }
    }
    return text.find('.') != std::string::npos;
}

// The first time, before the game ever ran, the settings start as the original game. The game fills
// in the rest of the file itself.
void WriteFirstConfig() {
    if (fs::exists(ConfigPath())) return;
    ConfigFile config;
    for (const auto& option : Options()) config.Set(option.section, option.key, option.values.front().second);
    config.Set("controls", "mode", "\"mouse\"");
    config.Set("launcher", "language", "\"en\"");
    // A new install has nothing new to show: a version's notes show after updating to it.
    if (IsVersion(BareVersion())) config.Set("launcher", "notes_seen", "\"" + BareVersion() + "\"");
    config.Save();
}

// ---------------------------------------------------------------------------------------------
// The controls. The game reads them from two places, and the launcher writes both:
//   - UserData\keyboard_bindings.dat: the keyboard, written by the game's input library (aurora,
//     lib/dolphin/pad/pad.cpp). After a 32-byte header ("KBND", version 3) come four players, each
//     with: one byte "the keyboard is on", 12 buttons {int32 key, uint16 button, 2 bytes padding}
//     and 10 stick and trigger directions {int32 key, uint16 direction, int16 influence}. Keys are
//     SDL scancodes (the USB key numbers); -1 is no key, -2 to -6 are mouse buttons.
//   - [controller] in Config.toml: the controller, one line per button, with names like "south"
//     (the bottom face button) or "left_trigger".
//
// The buttons are the game's (GameCube) buttons, which the runtime turns into the Wii Remote and
// Nunchuk (emulated_remote.cpp MapGameCubePad): A A, B B, X 1, Y 2, Start +, Z -, L Nunchuk Z,
// R Nunchuk C, the D-pad the D-pad.

const char* const kButtonNames[12] = {"a", "b", "x", "y", "start", "z", "l", "r", "up", "down", "left", "right"};
const uint16_t kButtonIds[12] = {0x0100, 0x0200, 0x0400, 0x0800, 0x1000, 0x0010, 0x0040, 0x0020, 0x0008, 0x0004, 0x0001, 0x0002};
// The Nunchuk stick: the first four directions of the file.
const char* const kStickNames[4] = {"stickRight", "stickLeft", "stickUp", "stickDown"};
constexpr int kAxisTriggerL = 8, kAxisTriggerR = 9;

// The keys a new player starts with (the same as the game's "Reset to the default keys", in
// settings_overlay.cpp ApplyKeyboardPreset): A Space, B Left Shift, 1 and 2, + Enter, - Backspace,
// Z Q, C E, the arrows the D-pad, WASD the stick. The mouse is the pointer, so it is left alone.
const int32_t kDefaultKeys[12] = {44, 225, 30, 31, 40, 42, 20, 8, 82, 81, 80, 79};
const int32_t kDefaultAxisKeys[10] = {7, 4, 26, 22, 15, 13, 12, 14, 20, 8};
// The controller buttons a new player starts with (aurora's own, for any XInput-like controller).
const char* const kDefaultPad[12] = {"south", "east", "west", "north", "start", "right_shoulder", "unmapped", "unmapped",
                                     "dpad_up", "dpad_down", "dpad_left", "dpad_right"};

fs::path KeyboardPath() { return UserData() / L"keyboard_bindings.dat"; }

struct KeyboardFile {
    struct Player {
        bool on = false;
        int32_t buttons[12];
        int32_t axes[10];
        int16_t influence[10] = {};
    };
    std::array<Player, 4> players;

    KeyboardFile() {
        for (auto& player : players) {
            std::fill(std::begin(player.buttons), std::end(player.buttons), -1);
            std::fill(std::begin(player.axes), std::end(player.axes), -1);
        }
    }

    static constexpr size_t kHeader = 32, kPlayer = 1 + 12 * 8 + 10 * 8;

    static bool Exists() { return fs::exists(KeyboardPath()); }

    static KeyboardFile Load() {
        KeyboardFile file;
        const std::string data = ReadText(KeyboardPath());
        if (data.size() < kHeader + 4 * kPlayer || data.compare(0, 4, "KBND") != 0 || data[4] != 3) return file;
        auto read32 = [&](size_t at) { int32_t v; std::memcpy(&v, data.data() + at, 4); return v; };
        auto read16 = [&](size_t at) { int16_t v; std::memcpy(&v, data.data() + at, 2); return v; };
        for (size_t p = 0; p < 4; ++p) {
            const size_t at = kHeader + p * kPlayer;
            file.players[p].on = data[at] != 0;
            for (size_t i = 0; i < 12; ++i) file.players[p].buttons[i] = read32(at + 1 + i * 8);
            for (size_t i = 0; i < 10; ++i) {
                file.players[p].axes[i] = read32(at + 1 + 96 + i * 8);
                file.players[p].influence[i] = read16(at + 1 + 96 + i * 8 + 6);
            }
        }
        return file;
    }

    void Save() const {
        std::string data(kHeader + 4 * kPlayer, '\0');
        std::memcpy(data.data(), "KBND", 4);
        data[4] = 3;
        auto write = [&](size_t at, const void* value, size_t size) { std::memcpy(data.data() + at, value, size); };
        for (size_t p = 0; p < 4; ++p) {
            const size_t at = kHeader + p * kPlayer;
            data[at] = players[p].on ? 1 : 0;
            for (size_t i = 0; i < 12; ++i) {
                write(at + 1 + i * 8, &players[p].buttons[i], 4);
                write(at + 1 + i * 8 + 4, &kButtonIds[i], 2);
            }
            for (size_t i = 0; i < 10; ++i) {
                const uint16_t direction = static_cast<uint16_t>(i);
                write(at + 1 + 96 + i * 8, &players[p].axes[i], 4);
                write(at + 1 + 96 + i * 8 + 4, &direction, 2);
                write(at + 1 + 96 + i * 8 + 6, &players[p].influence[i], 2);
            }
        }
        WriteText(KeyboardPath(), data);
    }

    void SetDefaults(Player& player) {
        player.on = true;
        std::copy(std::begin(kDefaultKeys), std::end(kDefaultKeys), player.buttons);
        std::copy(std::begin(kDefaultAxisKeys), std::end(kDefaultAxisKeys), player.axes);
    }
};

// The first time, the keyboard is on with the default keys, so the game can be played right away.
void WriteFirstKeyboard() {
    if (KeyboardFile::Exists()) return;
    KeyboardFile file;
    file.SetDefaults(file.players[0]);
    file.Save();
}

int ButtonIndex(const std::wstring& name) {
    for (int i = 0; i < 12; ++i) if (Wide(kButtonNames[i]) == name) return i;
    return -1;
}

int StickIndex(const std::wstring& name) {
    for (int i = 0; i < 4; ++i) if (Wide(kStickNames[i]) == name) return i;
    return -1;
}

// A [controller] line is "name" or "name,second name"; a name may end in "@threshold".
std::string PadPrimary(const std::string& value) {
    std::string name = ConfigFile::Strip(value.substr(0, value.find(',')));
    return name.substr(0, name.find('@'));
}

// What the page shows for the controller button of game button i.
std::string PadShown(const ConfigFile& config, int i) {
    std::string name = PadPrimary(config.Get("controller", kButtonNames[i]).value_or(kDefaultPad[i]));
    // L and R left alone follow the triggers.
    if (name == "unmapped" && i == 6) return "left_trigger";
    if (name == "unmapped" && i == 7) return "right_trigger";
    return name;
}

// Trauma Center's motions on the keyboard: the page's name for each, its line in Config.toml
// [controls] (read by the game, WiiCompiled's runtime_config.h) and the key it starts with, as SDL
// key numbers (R, F, Z, X). Unlike the buttons, they are not GameCube buttons: the game reads them
// itself, and they only push, pull or turn the emulated Wii Remote.
struct MotionKey {
    const wchar_t* action;
    const char* setting;
    int32_t key;
};
const MotionKey kMotionKeys[4] = {
    {L"push", "push_key", 21}, {L"pull", "pull_key", 9}, {L"turnLeft", "turn_left_key", 29}, {L"turnRight", "turn_right_key", 27}};

int32_t MotionKeyValue(const ConfigFile& config, const MotionKey& motion) {
    try {
        const int32_t key = std::stoi(config.Get("controls", motion.setting).value_or(""));
        if (key > 0 && key < 512) return key;
    } catch (...) {
    }
    return motion.key;
}

std::wstring ControlsJson(const ConfigFile& config) {
    const KeyboardFile keyboard = KeyboardFile::Load();
    const auto& player = keyboard.players[0];
    std::wostringstream json;
    json << L"{\"keys\":{";
    for (int i = 0; i < 12; ++i) json << (i ? L"," : L"") << L"\"" << Wide(kButtonNames[i]) << L"\":" << player.buttons[i];
    for (int i = 0; i < 4; ++i) json << L",\"" << Wide(kStickNames[i]) << L"\":" << player.axes[i];
    for (const MotionKey& motion : kMotionKeys) json << L",\"" << motion.action << L"\":" << MotionKeyValue(config, motion);
    json << L"},\"pad\":{";
    for (int i = 0; i < 12; ++i) json << (i ? L"," : L"") << L"\"" << Wide(kButtonNames[i]) << L"\":" << JsonString(Wide(PadShown(config, i)));
    json << L"}}";
    return json.str();
}

// A key for a button, a stick direction or a motion. The keyboard turns on with a button's.
void SetKey(const std::wstring& action, int32_t key) {
    for (const MotionKey& motion : kMotionKeys) {
        if (action != motion.action) continue;
        ConfigFile config = ConfigFile::Load();
        config.Set("controls", motion.setting, std::to_string(key));
        config.Save();
        return;
    }
    KeyboardFile keyboard = KeyboardFile::Load();
    auto& player = keyboard.players[0];
    if (const int i = ButtonIndex(action); i >= 0) {
        player.buttons[i] = key;
        // Nunchuk Z and C also follow the analog triggers, so those move with them.
        if (i == 6) player.axes[kAxisTriggerL] = key;
        if (i == 7) player.axes[kAxisTriggerR] = key;
    } else if (const int i = StickIndex(action); i >= 0) {
        player.axes[i] = key;
    } else {
        return;
    }
    player.on = true;
    keyboard.Save();
}

// A controller button ("south", "left_trigger"...) for a button. A second button someone wrote by
// hand in Config.toml stays.
void SetPad(const std::wstring& action, const std::string& value) {
    const int i = ButtonIndex(action);
    if (i < 0) return;
    ConfigFile config = ConfigFile::Load();
    const std::string old = config.Get("controller", kButtonNames[i]).value_or("");
    const auto comma = old.find(',');
    config.Set("controller", kButtonNames[i], "\"" + value + (comma == std::string::npos ? "" : old.substr(comma)) + "\"");
    config.Save();
}

void ResetControls() {
    KeyboardFile keyboard = KeyboardFile::Load();
    keyboard.SetDefaults(keyboard.players[0]);
    keyboard.Save();
    ConfigFile config = ConfigFile::Load();
    for (int i = 0; i < 12; ++i) config.Set("controller", kButtonNames[i], std::string("\"") + kDefaultPad[i] + "\"");
    for (const MotionKey& motion : kMotionKeys) config.Set("controls", motion.setting, std::to_string(motion.key));
    config.Save();
}

// ---------------------------------------------------------------------------------------------
// The window and the page.

HWND g_window = nullptr;
ICoreWebView2Controller* g_controller = nullptr;
ICoreWebView2* g_webview = nullptr;
bool g_hidden = false;  // "Open the game directly": the window waits hidden until it is needed

constexpr UINT WM_APP_POST = WM_APP + 1;  // lParam: a new std::wstring of JSON for the page
constexpr UINT WM_APP_DONE = WM_APP + 2;  // the preparation ended; wParam: its exit code
constexpr UINT WM_APP_SHOW = WM_APP + 3;  // the hidden window is needed after all
constexpr UINT WM_APP_PAIRED = WM_APP + 4;  // the Wii Remote search ended; wParam: remotes paired

void PostToPage(const std::wstring& json) {
    // From any thread: the page is only touched on the window's thread.
    PostMessageW(g_window, WM_APP_POST, 0, reinterpret_cast<LPARAM>(new std::wstring(json)));
}

void ShowLauncher() {
    if (!g_hidden) return;
    g_hidden = false;
    ShowWindow(g_window, SW_SHOWNORMAL);
    SetForegroundWindow(g_window);
}

// A COM callback from a lambda, for the few WebView2 handlers this program needs.
template <typename Interface, typename... Args>
class Callback final : public Interface {
public:
    explicit Callback(std::function<HRESULT(Args...)> function) : function_(std::move(function)) {}
    HRESULT STDMETHODCALLTYPE QueryInterface(REFIID riid, void** object) override {
        // WebView2 only asks a callback for IUnknown or for the handler interface it was given as;
        // the header has no IIDs to compare with under mingw, so every request gets this object.
        (void)riid;
        *object = this;
        AddRef();
        return S_OK;
    }
    ULONG STDMETHODCALLTYPE AddRef() override { return ++references_; }
    ULONG STDMETHODCALLTYPE Release() override {
        const ULONG left = --references_;
        if (left == 0) delete this;
        return left;
    }
    HRESULT STDMETHODCALLTYPE Invoke(Args... args) override { return function_(args...); }

private:
    std::function<HRESULT(Args...)> function_;
    std::atomic<ULONG> references_{1};
};

// ---------------------------------------------------------------------------------------------
// The preparation: play.ps1 -NoStart in a hidden PowerShell, read line by line.

struct Preparation {
    HANDLE job = nullptr;       // the PowerShell and everything it starts (the compiler), to cancel
    HANDLE process = nullptr;
    std::atomic<bool> running{false};
    std::atomic<bool> cancelled{false};
    bool startGameAfter = false;
    std::mutex errorLock;
    std::wstring error;         // what play.ps1 said when it stopped
};
Preparation g_prep;

// Turns a line that play.ps1 (or the compiler under it) printed into the page's progress.
void ReadProgressLine(const std::wstring& line, int& stage, double& fraction) {
    auto has = [&](const wchar_t* text) { return line.find(text) != std::wstring::npos; };
    if (has(L"== Extracting")) { stage = 0; fraction = 0; }
    else if (has(L"== Translating") || has(L"== The translation is current")) { stage = 1; fraction = has(L"current") ? 1 : 0; }
    else if (has(L"== Configuring")) { stage = 2; fraction = 0; }
    else if (has(L"== Compiling")) { stage = 2; fraction = 0.02; }
    else if (has(L"== Copying")) { stage = 2; fraction = 0.98; }
    else if (stage == 2 && line.size() > 3 && line[0] == L'[') {
        // Ninja: "[123/4567] Building CXX object ...".
        unsigned done = 0, total = 0;
        if (swscanf(line.c_str(), L"[%u/%u]", &done, &total) == 2 && total) fraction = std::min(0.97, 0.02 + 0.95 * done / total);
    } else if (stage == 0) {
        // nodtool shows how far the extraction is as a percentage.
        const auto percent = line.rfind(L'%');
        if (percent != std::wstring::npos && percent > 0) {
            size_t begin = percent;
            while (begin > 0 && (iswdigit(line[begin - 1]) || line[begin - 1] == L'.')) --begin;
            if (begin < percent) fraction = std::min(1.0, _wtof(line.substr(begin, percent - begin).c_str()) / 100.0);
        }
    }
}

// play.ps1 stops with "error: <message>" (its trap); Windows PowerShell's own form is
// "<path>\play.ps1 : <message>". The message, or "" for any other line.
std::wstring ScriptError(const std::wstring& line) {
    if (line.rfind(L"error: ", 0) == 0) return Trim(line.substr(7));
    const auto at = line.find(L"play.ps1 : ");
    return at == std::wstring::npos ? std::wstring() : Trim(line.substr(at + 11));
}

// The lines PowerShell adds under an error ("At line:1 char:1", "+ CategoryInfo ...").
bool IsPowerShellNoise(const std::wstring& line) {
    return line.rfind(L"At ", 0) == 0 || line.rfind(L"+ ", 0) == 0 || line.rfind(L"    + ", 0) == 0;
}

void SendProgress(int stage, double fraction) {
    std::wostringstream json;
    json << L"{\"type\":\"progress\",\"stage\":" << stage << L",\"fraction\":" << fraction << L"}";
    PostToPage(json.str());
}

// arguments: what goes after "play.ps1 -NoStart": -Disc "<image>", -Game <ID>, -Rebuild.
void StartPreparation(bool startGameAfter, const std::wstring& arguments) {
    if (g_prep.running) return;
    g_prep.running = true;
    g_prep.cancelled = false;
    g_prep.startGameAfter = startGameAfter;
    { std::lock_guard lock(g_prep.errorLock); g_prep.error.clear(); }
    // Preparing shows its steps from the start. Playing first checks, in a second or two, that the
    // game is current; the steps show only if there is real work (a new disc, a changed package).
    if (!startGameAfter) SendProgress(0, 0);

    std::wstring command = L"powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File \"" +
                           (Root() / L"play.ps1").wstring() + L"\" -NoStart " + arguments;

    SECURITY_ATTRIBUTES inherit{sizeof(inherit), nullptr, TRUE};
    HANDLE readEnd = nullptr, writeEnd = nullptr;
    CreatePipe(&readEnd, &writeEnd, &inherit, 0);
    SetHandleInformation(readEnd, HANDLE_FLAG_INHERIT, 0);

    STARTUPINFOW startup{sizeof(startup)};
    startup.dwFlags = STARTF_USESTDHANDLES;
    startup.hStdOutput = writeEnd;
    startup.hStdError = writeEnd;
    startup.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
    PROCESS_INFORMATION process{};

    // A job, so that cancelling also stops the compiler the script started.
    g_prep.job = CreateJobObjectW(nullptr, nullptr);
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits{};
    limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
    SetInformationJobObject(g_prep.job, JobObjectExtendedLimitInformation, &limits, sizeof(limits));

    const BOOL started = CreateProcessW(nullptr, command.data(), nullptr, nullptr, TRUE,
                                        CREATE_NO_WINDOW | CREATE_SUSPENDED, nullptr, Root().c_str(), &startup, &process);
    CloseHandle(writeEnd);
    if (!started) {
        CloseHandle(readEnd);
        { std::lock_guard lock(g_prep.errorLock); g_prep.error = L"PowerShell could not be started."; }
        PostMessageW(g_window, WM_APP_DONE, 1, 0);
        return;
    }
    AssignProcessToJobObject(g_prep.job, process.hProcess);
    ResumeThread(process.hThread);
    CloseHandle(process.hThread);
    g_prep.process = process.hProcess;

    std::thread([readEnd, processHandle = process.hProcess, showSteps = !startGameAfter]() mutable {
        int stage = 0;
        double fraction = 0;
        std::string pending;
        std::wstring lastLine;
        char buffer[4096];
        DWORD read = 0;
        // Everything the preparation prints, as it prints it (the build tools' own lines too), kept in
        // UserData\Logs\prepare.log until the next one: when it fails, that file says why. The
        // game's own log is another file (Logs\<date>\console.log).
        // Todo lo que imprime la preparación queda en UserData\Logs\prepare.log.
        std::error_code ignored;
        fs::create_directories(UserData() / L"Logs", ignored);
        HANDLE log = CreateFileW((UserData() / L"Logs" / L"prepare.log").c_str(), GENERIC_WRITE, FILE_SHARE_READ, nullptr,
                                 CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
        // Windows PowerShell writes to a pipe in the console's code page.
        while (ReadFile(readEnd, buffer, sizeof(buffer), &read, nullptr) && read) {
            if (log != INVALID_HANDLE_VALUE) {
                DWORD written = 0;
                WriteFile(log, buffer, read, &written, nullptr);
            }
            pending.append(buffer, read);
            size_t end;
            while ((end = pending.find_first_of("\r\n")) != std::string::npos) {
                const std::wstring line = Trim(Wide(pending.substr(0, end), CP_OEMCP));
                pending.erase(0, end + 1);
                if (line.empty()) continue;
                const int oldStage = stage;
                const double oldFraction = fraction;
                ReadProgressLine(line, stage, fraction);
                // Real work: extracting, translating (not "is current"), configuring the build, or
                // compiling something. A hidden window shows for it.
                if (!showSteps && (line.find(L"== Extracting") != std::wstring::npos ||
                                   line.find(L"== Translating") != std::wstring::npos ||
                                   line.find(L"== Configuring") != std::wstring::npos ||
                                   (line.size() > 1 && line[0] == L'[' && line.find(L'/') != std::wstring::npos))) {
                    showSteps = true;
                    PostMessageW(g_window, WM_APP_SHOW, 0, 0);
                    SendProgress(stage, fraction);
                }
                if (showSteps && (stage != oldStage || fraction - oldFraction > 0.004)) SendProgress(stage, fraction);
                // Where the script stopped: its own message, or the last line it printed.
                if (const std::wstring message = ScriptError(line); !message.empty()) {
                    std::lock_guard lock(g_prep.errorLock);
                    g_prep.error = message;
                } else if (!IsPowerShellNoise(line)) {
                    lastLine = line;
                }
            }
        }
        CloseHandle(readEnd);
        WaitForSingleObject(processHandle, INFINITE);
        DWORD exitCode = 1;
        GetExitCodeProcess(processHandle, &exitCode);
        if (log != INVALID_HANDLE_VALUE) {
            const std::string end = "\r\n[launcher] the preparation ended with exit code " + std::to_string(exitCode) + "\r\n";
            DWORD written = 0;
            WriteFile(log, end.data(), static_cast<DWORD>(end.size()), &written, nullptr);
            CloseHandle(log);
        }
        {
            std::lock_guard lock(g_prep.errorLock);
            if (g_prep.error.empty()) g_prep.error = lastLine;
        }
        PostMessageW(g_window, WM_APP_DONE, exitCode, 0);
    }).detach();
}

void CancelPreparation() {
    if (!g_prep.running) return;
    g_prep.cancelled = true;
    TerminateJobObject(g_prep.job, 1);
}

// "-Game <ID>" for the disc that plays, so play.ps1 builds that one.
std::wstring CurrentDiscArgument() {
    const DiscKind* current = DiscList::Load().Current();
    return current ? std::wstring(L"-Game ") + current->id : std::wstring();
}

// Started by RecompLauncher (it sets RECOMPLAUNCHER=1 for what it starts; see docs/RECOMPLAUNCHER.md):
// RecompLauncher takes the end of this program for the end of the game, and backs up the saves then.
// So the launcher hides and stays until the game closes, instead of closing as soon as it starts.
bool StartedByRecompLauncher() {
    wchar_t value[8] = {};
    return GetEnvironmentVariableW(L"RECOMPLAUNCHER", value, 8) > 0 && std::wstring(value) == L"1";
}

void StartGame() {
    const DiscKind* current = DiscList::Load().Current();
    if (!current) return;
    const fs::path exe = GameExe(*current);
    STARTUPINFOW startup{sizeof(startup)};
    PROCESS_INFORMATION process{};
    std::wstring command = L"\"" + exe.wstring() + L"\"";
    if (CreateProcessW(nullptr, command.data(), nullptr, nullptr, FALSE, 0, nullptr, exe.parent_path().c_str(), &startup,
                       &process)) {
        CloseHandle(process.hThread);
        if (StartedByRecompLauncher()) {
            ShowWindow(g_window, SW_HIDE);
            g_hidden = true;
            std::thread([game = process.hProcess, window = g_window] {
                WaitForSingleObject(game, INFINITE);
                CloseHandle(game);
                PostMessageW(window, WM_CLOSE, 0, 0);
            }).detach();
            return;
        }
        CloseHandle(process.hProcess);
        DestroyWindow(g_window);
    }
}

// ---------------------------------------------------------------------------------------------
// Without a window, for RecompLauncher's Easy Setup (docs/RECOMPLAUNCHER.md): RecompLauncher asks for
// the player's disc and runs the setup step, then on Play starts the game.
//   Launcher.exe --prepare --game=<disc image>  prepares the game, like the Prepare button, printing
//                                               "progress <0 to 1> <text>" lines as it goes
//   Launcher.exe --prepare                      the same for the disc chosen before (after an update)
//   Launcher.exe --play                         starts the prepared game and waits until it closes
// Game\prepared.txt marks a finished preparation: it goes when one starts, and comes back when one
// ends well. Without these arguments the launcher opens its window, as always.
//
// Sin ventana, para RecompLauncher: --prepare prepara el juego del disco que se le da y va diciendo
// cuánto falta; --play abre el juego preparado y espera a que se cierre.

fs::path PreparedMark() { return Root() / L"Game" / L"prepared.txt"; }

// What RecompLauncher reads: this program's output, or, run by hand from a command prompt, that prompt.
class ConsoleOutput {
public:
    ConsoleOutput() {
        handle_ = GetStdHandle(STD_OUTPUT_HANDLE);
        if ((handle_ == nullptr || handle_ == INVALID_HANDLE_VALUE) && AttachConsole(ATTACH_PARENT_PROCESS)) {
            handle_ = CreateFileW(L"CONOUT$", GENERIC_WRITE, FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, 0, nullptr);
        }
    }
    void Line(const std::wstring& text) const {
        if (handle_ == nullptr || handle_ == INVALID_HANDLE_VALUE) return;
        const std::string bytes = Utf8(text) + "\n";  // UTF-8, as RecompLauncher reads it
        DWORD written = 0;
        WriteFile(handle_, bytes.data(), static_cast<DWORD>(bytes.size()), &written, nullptr);
    }

private:
    HANDLE handle_ = nullptr;
};

// The whole preparation as one number from 0 to 1: extracting the image, translating, then
// compiling, which takes most of the time.
double OverallProgress(int stage, double fraction) {
    static const double kStart[] = {0.0, 0.1, 0.2};
    static const double kSize[] = {0.1, 0.1, 0.8};
    return std::clamp(kStart[stage] + kSize[stage] * fraction, 0.0, 1.0);
}

std::wstring ProgressLine(double overall, int stage) {
    static const wchar_t* const kText[] = {L"Extracting the disc image", L"Translating the game", L"Compiling the game"};
    wchar_t number[16];
    swprintf(number, std::size(number), L"%.3f", overall);
    return std::wstring(L"progress ") + number + L" " + kText[stage];
}

int PrepareWithoutWindow(const std::wstring& disc) {
    const ConsoleOutput out;
    std::error_code ignored;
    fs::remove(PreparedMark(), ignored);
    const std::wstring arguments = disc.empty() ? CurrentDiscArgument() : L"-Disc \"" + disc + L"\"";
    if (arguments.empty()) {
        out.Line(L"wrong-input game Choose your disc image of Trauma Center: Second Opinion, USA or Europe.");
        return 2;
    }
    out.Line(L"progress 0 Checking the game");

    std::wstring command = L"powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File \"" +
                           (Root() / L"play.ps1").wstring() + L"\" -NoStart " + arguments;
    SECURITY_ATTRIBUTES inherit{sizeof(inherit), nullptr, TRUE};
    HANDLE readEnd = nullptr, writeEnd = nullptr;
    CreatePipe(&readEnd, &writeEnd, &inherit, 0);
    SetHandleInformation(readEnd, HANDLE_FLAG_INHERIT, 0);
    STARTUPINFOW startup{sizeof(startup)};
    startup.dwFlags = STARTF_USESTDHANDLES;
    startup.hStdOutput = writeEnd;
    startup.hStdError = writeEnd;
    startup.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
    PROCESS_INFORMATION process{};
    // A job, so that the compiler goes too when RecompLauncher cancels the step and ends this program.
    HANDLE job = CreateJobObjectW(nullptr, nullptr);
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits{};
    limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
    SetInformationJobObject(job, JobObjectExtendedLimitInformation, &limits, sizeof(limits));
    const BOOL started = CreateProcessW(nullptr, command.data(), nullptr, nullptr, TRUE, CREATE_NO_WINDOW | CREATE_SUSPENDED,
                                        nullptr, Root().c_str(), &startup, &process);
    CloseHandle(writeEnd);
    if (!started) {
        CloseHandle(readEnd);
        out.Line(L"Windows PowerShell could not be started.");
        return 1;
    }
    AssignProcessToJobObject(job, process.hProcess);
    ResumeThread(process.hThread);
    CloseHandle(process.hThread);

    int stage = 0;
    double fraction = 0, shown = 0;
    bool alreadyBuilt = false;
    std::wstring error, lastLine;
    std::string pending;
    char buffer[4096];
    DWORD read = 0;
    while (ReadFile(readEnd, buffer, sizeof(buffer), &read, nullptr) && read) {
        pending.append(buffer, read);
        size_t end;
        while ((end = pending.find_first_of("\r\n")) != std::string::npos) {
            // Windows PowerShell writes to a pipe in the console's code page.
            const std::wstring line = Trim(Wide(pending.substr(0, end), CP_OEMCP));
            pending.erase(0, end + 1);
            if (line.empty()) continue;
            out.Line(line);  // everything, for the full log RecompLauncher keeps
            if (line.find(L"== The game for this disc is current") != std::wstring::npos) alreadyBuilt = true;
            if (const std::wstring message = ScriptError(line); !message.empty()) error = message;
            else if (!IsPowerShellNoise(line)) lastLine = line;
            const int oldStage = stage;
            ReadProgressLine(line, stage, fraction);
            const double overall = OverallProgress(stage, fraction);
            if (stage != oldStage || overall - shown >= 0.01) {
                shown = overall;
                out.Line(ProgressLine(overall, stage));
            }
        }
    }
    CloseHandle(readEnd);
    WaitForSingleObject(process.hProcess, INFINITE);
    DWORD exitCode = 1;
    GetExitCodeProcess(process.hProcess, &exitCode);
    CloseHandle(process.hProcess);
    CloseHandle(job);

    if (exitCode == 0) {
        const DiscKind* current = DiscList::Load().Current();
        WriteText(PreparedMark(), (current ? Utf8(current->id) : std::string()) + "\r\n");
        out.Line(alreadyBuilt ? L"progress 1 Already built" : L"progress 1 Ready to play");
        return 0;
    }
    if (error.empty()) error = lastLine;
    // Not a disc of this game, or not a disc image at all: RecompLauncher asks for the disc again.
    if (error.rfind(L"This disc is ", 0) == 0 || error.find(L"is not a disc image") != std::wstring::npos ||
        error.find(L"does not exist") != std::wstring::npos) {
        out.Line(L"wrong-input game " + error);
    } else {
        out.Line(error.empty() ? std::wstring(L"The preparation stopped.") : error);
    }
    return exitCode == 0 ? 1 : static_cast<int>(exitCode);
}

// The game's exit code, or -1 when no game is prepared yet (then the launcher's window opens).
int PlayWithoutWindow() {
    const DiscKind* current = DiscList::Load().Current();
    if (!current || !IsBuilt(*current)) return -1;
    const fs::path exe = GameExe(*current);
    STARTUPINFOW startup{sizeof(startup)};
    PROCESS_INFORMATION process{};
    std::wstring command = L"\"" + exe.wstring() + L"\"";
    if (!CreateProcessW(nullptr, command.data(), nullptr, nullptr, FALSE, 0, nullptr, exe.parent_path().c_str(), &startup,
                        &process)) {
        return -1;
    }
    CloseHandle(process.hThread);
    WaitForSingleObject(process.hProcess, INFINITE);
    DWORD exitCode = 0;
    GetExitCodeProcess(process.hProcess, &exitCode);
    CloseHandle(process.hProcess);
    return static_cast<int>(exitCode);
}

// ---------------------------------------------------------------------------------------------
// The Wii Remote. The same pairing as the runtime's (WiiCompiled's runtime/src/wiimote/
// wiimote_platform_windows.cpp DiscoverAndPair): look for remotes in pairing mode with an inquiry,
// authenticate each with the PIN the remote expects and turn on its HID service, so Windows keeps it
// and the game finds it as a HID device when it starts.

#ifndef BLUETOOTH_SERVICE_ENABLE
#define BLUETOOTH_SERVICE_ENABLE 0x01
#endif
const GUID kHidServiceClass = {0x00001124, 0x0000, 0x1000, {0x80, 0x00, 0x00, 0x80, 0x5F, 0x9B, 0x34, 0xFB}};
constexpr UCHAR kInquiryUnits = 4;  // each 1.28 s: about five seconds of looking

struct Radio {
    HANDLE handle = nullptr;
    BLUETOOTH_RADIO_INFO info{};
};

std::vector<Radio> OpenRadios() {
    std::vector<Radio> radios;
    BLUETOOTH_FIND_RADIO_PARAMS params{sizeof(params)};
    HANDLE radio = nullptr;
    HBLUETOOTH_RADIO_FIND find = BluetoothFindFirstRadio(&params, &radio);
    if (find == nullptr) return radios;
    do {
        Radio entry;
        entry.handle = radio;
        entry.info.dwSize = sizeof(entry.info);
        if (BluetoothGetRadioInfo(radio, &entry.info) == ERROR_SUCCESS) radios.push_back(entry);
        else CloseHandle(radio);
    } while (BluetoothFindNextRadio(find, &radio));
    BluetoothFindRadioClose(find);
    return radios;
}

void CloseRadios(std::vector<Radio>& radios) {
    for (const Radio& radio : radios) CloseHandle(radio.handle);
    radios.clear();
}

bool IsRemoteName(const WCHAR* name) {
    const std::wstring text = name;
    return text.rfind(L"Nintendo RVL-CNT-01", 0) == 0 && text.find(L"-UC") == std::wstring::npos;
}

std::vector<BLUETOOTH_DEVICE_INFO> Devices(const Radio& radio, bool inquiry) {
    std::vector<BLUETOOTH_DEVICE_INFO> devices;
    BLUETOOTH_DEVICE_SEARCH_PARAMS params{sizeof(params)};
    params.fReturnAuthenticated = TRUE;
    params.fReturnRemembered = TRUE;
    params.fReturnUnknown = TRUE;
    params.fReturnConnected = TRUE;
    params.fIssueInquiry = inquiry ? TRUE : FALSE;
    params.cTimeoutMultiplier = inquiry ? kInquiryUnits : 0;
    params.hRadio = radio.handle;
    BLUETOOTH_DEVICE_INFO device{sizeof(device)};
    HBLUETOOTH_DEVICE_FIND find = BluetoothFindFirstDevice(&params, &device);
    if (find == nullptr) return devices;
    do {
        devices.push_back(device);
        device = BLUETOOTH_DEVICE_INFO{sizeof(device)};
    } while (BluetoothFindNextDevice(find, &device));
    BluetoothFindDeviceClose(find);
    return devices;
}

// The remote takes the host's address as PIN after its SYNC button, its own address after 1+2;
// both as raw bytes, least significant first. BluetoothAuthenticateDevice is the old call that
// takes a PIN; not every compiler's headers still declare it, so it is looked up in Windows itself.
DWORD Authenticate(const Radio& radio, BLUETOOTH_DEVICE_INFO& device, const BLUETOOTH_ADDRESS& pinAddress) {
    using AuthenticateFunction = DWORD(WINAPI*)(HWND, HANDLE, BLUETOOTH_DEVICE_INFO*, PWSTR, ULONG);
    static const auto authenticate = [] {
        for (const wchar_t* library : {L"BluetoothApis.dll", L"bthprops.cpl"}) {
            if (HMODULE module = LoadLibraryW(library)) {
                if (FARPROC found = GetProcAddress(module, "BluetoothAuthenticateDevice")) return reinterpret_cast<AuthenticateFunction>(reinterpret_cast<void*>(found));
            }
        }
        return AuthenticateFunction{};
    }();
    if (!authenticate) return ERROR_NOT_SUPPORTED;
    WCHAR pin[6];
    for (int i = 0; i < 6; ++i) pin[i] = pinAddress.rgBytes[i];
    return authenticate(nullptr, radio.handle, &device, pin, 6);
}

// Whether the computer has Bluetooth, and whether Windows already has a Wii Remote paired (it
// reconnects with any button). Cheap: no inquiry.
std::pair<bool, bool> WiiRemoteState() {
    std::vector<Radio> radios = OpenRadios();
    bool paired = false;
    for (const Radio& radio : radios) {
        for (const auto& device : Devices(radio, false)) {
            if (IsRemoteName(device.szName) && (device.fAuthenticated || device.fConnected)) paired = true;
        }
    }
    const bool bluetooth = !radios.empty();
    CloseRadios(radios);
    return {bluetooth, paired};
}

std::atomic<bool> g_pairing{false};

int PairWiiRemotes() {
    std::vector<Radio> radios = OpenRadios();
    int paired = 0;
    for (const Radio& radio : radios) {
        // A remote Windows remembers without a bond can never reconnect.
        for (BLUETOOTH_DEVICE_INFO& device : Devices(radio, false)) {
            if (IsRemoteName(device.szName) && device.fRemembered && !device.fConnected && !device.fAuthenticated) {
                BluetoothRemoveDevice(&device.Address);
            }
        }
        std::vector<ULONGLONG> seen;
        for (BLUETOOTH_DEVICE_INFO& found : Devices(radio, true)) {
            if (!IsRemoteName(found.szName) || std::find(seen.begin(), seen.end(), found.Address.ullLong) != seen.end()) continue;
            seen.push_back(found.Address.ullLong);
            BLUETOOTH_DEVICE_INFO device = found;
            BluetoothGetDeviceInfo(radio.handle, &device);
            if (device.fConnected) { ++paired; continue; }
            if (device.fRemembered) {
                // Paired before, but in pairing mode now: it forgot this computer.
                BluetoothRemoveDevice(&device.Address);
                device.fAuthenticated = FALSE;
                device.fRemembered = FALSE;
            }
            DWORD result = Authenticate(radio, device, radio.info.address);
            if (result != ERROR_SUCCESS) result = Authenticate(radio, device, device.Address);
            if (result == ERROR_SUCCESS) {
                // Windows only keeps the pairing once the services were read.
                DWORD count = 0;
                BluetoothEnumerateInstalledServices(radio.handle, &device, &count, nullptr);
            }
            const DWORD service = BluetoothSetServiceState(radio.handle, &device, const_cast<GUID*>(&kHidServiceClass), BLUETOOTH_SERVICE_ENABLE);
            if (result == ERROR_SUCCESS || service == ERROR_SUCCESS) ++paired;
        }
    }
    CloseRadios(radios);
    return paired;
}

void StartPairing() {
    if (g_pairing.exchange(true)) return;
    PostToPage(L"{\"type\":\"wii\",\"state\":\"searching\"}");
    std::thread([] {
        const int paired = PairWiiRemotes();
        PostMessageW(g_window, WM_APP_PAIRED, static_cast<WPARAM>(paired), 0);
    }).detach();
}

// ---------------------------------------------------------------------------------------------
// What the page shows about the game.

const wchar_t* CurrentStatus() {
    if (g_prep.running) return L"preparing";
    const DiscKind* current = DiscList::Load().Current();
    return current && IsBuilt(*current) ? L"ready" : L"notPrepared";
}

std::wstring StateJson() {
    const ConfigFile config = ConfigFile::Load();
    const DiscList discs = DiscList::Load();
    const DiscKind* current = discs.Current();
    std::wostringstream json;
    json << L"{\"type\":\"state\",\"status\":\"" << CurrentStatus() << L"\",\"current\":"
         << (current ? JsonString(current->id) : L"null") << L",\"discs\":{";
    bool first = true;
    for (const auto& disc : kDiscs) {
        json << (first ? L"" : L",") << L"\"" << disc.id << L"\":";
        first = false;
        const auto found = discs.entries.find(disc.id);
        if (found == discs.entries.end()) { json << L"null"; continue; }
        json << L"{\"path\":" << JsonString(found->second) << L",\"built\":" << (IsBuilt(disc) ? L"true" : L"false") << L"}";
    }
    const std::wstring version = Trim(Wide(ReadText(Root() / L"version.txt")));
    json << L"},\"version\":" << JsonString(version.empty() ? L"dev" : version);
    // RecompLauncher updates the game itself, so then the page does not look for new versions.
    json << L",\"recompLauncher\":" << (StartedByRecompLauncher() ? L"true" : L"false");
    // After an update (the version whose notes were last shown is another one), the page shows this
    // version's notes once.
    const std::string bare = BareVersion();
    if (IsVersion(bare) && config.Get("launcher", "notes_seen").value_or("") != bare)
        json << L",\"whatsNewFor\":" << JsonString(Wide(bare));
    json << L",\"uiLanguage\":" << JsonString(Wide(config.Get("launcher", "language").value_or("en")));
    json << L",\"options\":{\"controlMode\":" << JsonString(Wide(ControlModeChoice(config)));
    for (const auto& option : Options()) json << L",\"" << Wide(option.page) << L"\":" << JsonString(Wide(PageChoice(option, config)));
    const auto [bluetooth, paired] = WiiRemoteState();
    json << L"},\"controls\":" << ControlsJson(config) << L",\"wii\":{\"bluetooth\":" << (bluetooth ? L"true" : L"false")
         << L",\"paired\":" << (paired ? L"true" : L"false") << L"}}";
    return json.str();
}

bool IsDiscImage(const fs::path& path) {
    std::wstring extension = path.extension().wstring();
    std::transform(extension.begin(), extension.end(), extension.begin(), ::towlower);
    return extension == L".rvz" || extension == L".iso" || extension == L".wbfs" || extension == L".wia" || extension == L".ciso" ||
           extension == L".gcz";
}

// A disc image chosen (in the dialog or dropped): play.ps1 extracts it, finds which disc it is and
// remembers it as the one that plays.
void PrepareDisc(const fs::path& image) {
    if (g_prep.running) return;
    StartPreparation(false, L"-Disc \"" + image.wstring() + L"\"");
}

void ChooseDisc() {
    wchar_t file[MAX_PATH * 4] = L"";
    OPENFILENAMEW dialog{sizeof(dialog)};
    dialog.hwndOwner = g_window;
    dialog.lpstrFilter = L"Wii disc image (*.rvz;*.iso;*.wbfs;*.wia;*.ciso;*.gcz)\0*.rvz;*.iso;*.wbfs;*.wia;*.ciso;*.gcz\0All files\0*.*\0";
    dialog.lpstrFile = file;
    dialog.nMaxFile = static_cast<DWORD>(std::size(file));
    dialog.lpstrTitle = L"Trauma Center: Second Opinion (RKDEEB, RKDP01)";
    dialog.Flags = OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_NOCHANGEDIR;
    if (GetOpenFileNameW(&dialog)) PrepareDisc(file);
}

void SelectDisc(const std::wstring& id) {
    DiscList list = DiscList::Load();
    if (!FindDisc(id) || !list.entries.count(id)) return;
    list.entries[L"current"] = id;
    list.Save();
}

void OpenNewestLog() {
    fs::path newest;
    fs::file_time_type newestTime{};
    std::error_code error;
    for (const auto& entry : fs::directory_iterator(UserData() / L"Logs", error)) {
        const fs::path log = entry.path() / L"console.log";
        if (!fs::exists(log)) continue;
        const auto time = fs::last_write_time(log, error);
        if (newest.empty() || time > newestTime) { newest = log; newestTime = time; }
    }
    if (newest.empty()) { PostToPage(L"{\"type\":\"toast\",\"key\":\"noLog\"}"); return; }
    ShellExecuteW(g_window, L"open", newest.c_str(), nullptr, nullptr, SW_SHOWNORMAL);
}

// ---------------------------------------------------------------------------------------------
// New versions. The page asks GitHub for the newest release and offers it (web/launcher.js
// lookForUpdate). Chosen, update.ps1 downloads this computer's package of that version while the
// page shows how far it is, then says "apply": the launcher closes, and the script (which goes on
// alone) puts the package over this folder and opens the launcher again. UserData is not in the
// package, so the saves and the settings stay. The same as in the Animal Parade port.
//
// Versiones nuevas: la página pregunta a GitHub por el release más nuevo y lo ofrece; update.ps1 baja
// el paquete, el launcher se cierra, el paquete se copia encima (UserData se queda) y el launcher se
// abre otra vez.

std::atomic<bool> g_updating{false};

std::wstring UpdateJson(double fraction, const std::wstring& error) {
    wchar_t number[16];
    swprintf(number, std::size(number), L"%.3f", fraction);
    return std::wstring(L"{\"type\":\"update\",\"fraction\":") + number + L",\"error\":" + JsonString(error) + L"}";
}

void StartUpdate(const std::string& version) {
    if (!IsVersion(version) || g_updating.exchange(true)) return;
    std::wstring command = L"powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File \"" +
                           (Root() / L"update.ps1").wstring() + L"\" -Version " + Wide(version) + L" -LauncherPid " +
                           std::to_wstring(GetCurrentProcessId());
    SECURITY_ATTRIBUTES inherit{sizeof(inherit), nullptr, TRUE};
    HANDLE readEnd = nullptr, writeEnd = nullptr;
    CreatePipe(&readEnd, &writeEnd, &inherit, 0);
    SetHandleInformation(readEnd, HANDLE_FLAG_INHERIT, 0);
    STARTUPINFOW startup{sizeof(startup)};
    startup.dwFlags = STARTF_USESTDHANDLES;
    startup.hStdOutput = writeEnd;
    startup.hStdError = writeEnd;
    startup.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
    PROCESS_INFORMATION process{};
    // Not in a job that closes with the launcher: the script has to outlive it.
    BOOL started = CreateProcessW(nullptr, command.data(), nullptr, nullptr, TRUE, CREATE_NO_WINDOW | CREATE_BREAKAWAY_FROM_JOB,
                                  nullptr, Root().c_str(), &startup, &process);
    if (!started) {
        started = CreateProcessW(nullptr, command.data(), nullptr, nullptr, TRUE, CREATE_NO_WINDOW, nullptr, Root().c_str(),
                                 &startup, &process);
    }
    CloseHandle(writeEnd);
    if (!started) {
        CloseHandle(readEnd);
        g_updating = false;
        PostToPage(UpdateJson(0, L"Windows PowerShell could not be started."));
        return;
    }
    CloseHandle(process.hThread);
    CloseHandle(process.hProcess);

    std::thread([readEnd] {
        std::string pending;
        std::wstring error;
        bool applying = false;
        char buffer[4096];
        DWORD read = 0;
        while (!applying && ReadFile(readEnd, buffer, sizeof(buffer), &read, nullptr) && read) {
            pending.append(buffer, read);
            size_t end;
            while ((end = pending.find_first_of("\r\n")) != std::string::npos) {
                // update.ps1 writes UTF-8 (its messages have accents).
                const std::wstring line = Trim(Wide(pending.substr(0, end)));
                pending.erase(0, end + 1);
                if (line.rfind(L"progress ", 0) == 0) PostToPage(UpdateJson(_wtof(line.c_str() + 9), L""));
                else if (line.rfind(L"error ", 0) == 0) error = line.substr(6);
                else if (line == L"apply") { applying = true; break; }
            }
        }
        CloseHandle(readEnd);
        if (applying) {
            // The script waits for this program to end before it replaces its files.
            PostMessageW(g_window, WM_CLOSE, 0, 0);
            return;
        }
        g_updating = false;
        PostToPage(UpdateJson(0, error.empty() ? L"update.ps1 stopped." : error));
    }).detach();
}

void OnPageMessage(const std::wstring& json) {
    auto message = ParseFlatJson(json);
    const std::wstring& cmd = message[L"cmd"];
    if (cmd == L"hello") {
        PostToPage(StateJson());
    } else if (cmd == L"chooseDisc") {
        ChooseDisc();
    } else if (cmd == L"selectDisc") {
        SelectDisc(message[L"id"]);
        PostToPage(StateJson());
    } else if (cmd == L"play" || cmd == L"prepare") {
        // A new version is downloading: the launcher closes soon, so nothing starts.
        if (g_updating) return;
        if (!DiscList::Load().Current()) { ChooseDisc(); return; }
        StartPreparation(cmd == L"play", CurrentDiscArgument());
    } else if (cmd == L"rebuild") {
        if (!g_updating && DiscList::Load().Current()) StartPreparation(false, CurrentDiscArgument() + L" -Rebuild");
    } else if (cmd == L"cancel") {
        CancelPreparation();
    } else if (cmd == L"setOption") {
        SetOption(Utf8(message[L"key"]), Utf8(message[L"value"]));
    } else if (cmd == L"resetOptions") {
        ResetOptions();
        PostToPage(StateJson());
    } else if (cmd == L"setKey") {
        try { SetKey(message[L"action"], std::stoi(message[L"scancode"])); } catch (...) {}
    } else if (cmd == L"setPad") {
        // Only the names the game knows: letters, digits and "_".
        const std::string value = Utf8(message[L"value"]);
        if (!value.empty() && std::all_of(value.begin(), value.end(), [](char c) { return isalnum(static_cast<unsigned char>(c)) || c == '_'; }))
            SetPad(message[L"action"], value);
    } else if (cmd == L"resetControls") {
        ResetControls();
        PostToPage(StateJson());
    } else if (cmd == L"pairWii") {
        StartPairing();
    } else if (cmd == L"openFolder") {
        std::error_code ignored;
        fs::create_directories(UserData(), ignored);
        ShellExecuteW(g_window, L"open", UserData().c_str(), nullptr, nullptr, SW_SHOWNORMAL);
    } else if (cmd == L"openLog") {
        OpenNewestLog();
    } else if (cmd == L"setUiLanguage") {
        ConfigFile config = ConfigFile::Load();
        config.Set("launcher", "language", message[L"value"] == L"es" ? "\"es\"" : "\"en\"");
        config.Save();
    } else if (cmd == L"update") {
        if (!g_prep.running) StartUpdate(Utf8(message[L"version"]));
    } else if (cmd == L"seenWhatsNew") {
        // The page closed the new version's notes: they do not show again.
        const std::string version = Utf8(message[L"version"]);
        if (IsVersion(version)) {
            ConfigFile config = ConfigFile::Load();
            config.Set("launcher", "notes_seen", "\"" + version + "\"");
            config.Save();
        }
    } else if (cmd == L"minimize") {
        ShowWindow(g_window, SW_MINIMIZE);
    } else if (cmd == L"drag") {
        // The page's title bar moves the window, like a normal one.
        ReleaseCapture();
        SendMessageW(g_window, WM_NCLBUTTONDOWN, HTCAPTION, 0);
    } else if (cmd == L"exit") {
        CancelPreparation();
        DestroyWindow(g_window);
    }
}

// ---------------------------------------------------------------------------------------------
// A file dropped on the window.
//
// The page takes the drop itself and sends the file along with a message (launcher.js,
// postMessageWithAdditionalObjects); DroppedFilePath reads its path. Left to WebView2, a dropped
// .rvz or .iso became a download, with Edge's download window instead of the disc being prepared.
//
// The bundled WebView2.h (OpenWebView2Loader, 2022) is older than the three interfaces this needs,
// so they are declared here as in Microsoft's WebView2.h (SDK 1.0.1661 and later), with their IIDs.
// A WebView2 too old to have them never gets the file from the page: there the page leaves the drop
// to WebView2, which opens the file, and OnNavigationStarting catches that.

struct ICoreWebView2File : public IUnknown {
    virtual HRESULT STDMETHODCALLTYPE get_Path(LPWSTR* path) = 0;
};
struct ICoreWebView2ObjectCollectionView : public IUnknown {
    virtual HRESULT STDMETHODCALLTYPE get_Count(UINT32* count) = 0;
    virtual HRESULT STDMETHODCALLTYPE GetValueAtIndex(UINT32 index, IUnknown** value) = 0;
};
struct ICoreWebView2WebMessageReceivedEventArgs2 : public ICoreWebView2WebMessageReceivedEventArgs {
    virtual HRESULT STDMETHODCALLTYPE get_AdditionalObjects(ICoreWebView2ObjectCollectionView** objects) = 0;
};
const IID kWebMessageArgs2Iid = {0x06fc7ab7, 0xc90c, 0x4297, {0x93, 0x89, 0x33, 0xca, 0x01, 0xcf, 0x6d, 0x5e}};
const IID kFileIid = {0xf2c19559, 0x6bc1, 0x4583, {0xa7, 0x57, 0x90, 0x02, 0x1b, 0xe9, 0xaf, 0xec}};

// The path of the first file sent with a page message; empty when the message brought none.
std::wstring DroppedFilePath(ICoreWebView2WebMessageReceivedEventArgs* args) {
    std::wstring path;
    ICoreWebView2WebMessageReceivedEventArgs2* withObjects = nullptr;
    if (FAILED(args->QueryInterface(kWebMessageArgs2Iid, reinterpret_cast<void**>(&withObjects))) || !withObjects) return path;
    ICoreWebView2ObjectCollectionView* objects = nullptr;
    UINT32 count = 0;
    if (SUCCEEDED(withObjects->get_AdditionalObjects(&objects)) && objects && SUCCEEDED(objects->get_Count(&count))) {
        for (UINT32 index = 0; index < count && path.empty(); ++index) {
            IUnknown* object = nullptr;
            if (FAILED(objects->GetValueAtIndex(index, &object)) || !object) continue;
            ICoreWebView2File* file = nullptr;
            if (SUCCEEDED(object->QueryInterface(kFileIid, reinterpret_cast<void**>(&file))) && file) {
                LPWSTR value = nullptr;
                if (SUCCEEDED(file->get_Path(&value)) && value) {
                    path = value;
                    CoTaskMemFree(value);
                }
                file->Release();
            }
            object->Release();
        }
    }
    if (objects) objects->Release();
    withObjects->Release();
    return path;
}

// A disc image is taken as the disc chosen; anything else gets a word on the page.
void TakeDroppedFile(const fs::path& path) {
    if (IsDiscImage(path)) PrepareDisc(path);
    else PostToPage(L"{\"type\":\"toast\",\"key\":\"wrongDisc\"}");
}

// The file a file:// address names. Its %XX are the bytes of the path in UTF-8 (how WebView2 writes
// a space or a letter such as ñ); PathCreateFromUrlW reads them in the old code page instead, so it
// is only the fallback, for addresses this does not read (file://server/share/...).
bool FilePathFromUrl(const std::wstring& url, fs::path* out) {
    if (url.size() > 8 && _wcsnicmp(url.c_str(), L"file:///", 8) == 0) {
        std::string bytes;
        for (size_t i = 8; i < url.size(); ++i) {
            const wchar_t c = url[i];
            if (c == L'?' || c == L'#') break;
            if (c == L'%' && i + 2 < url.size() && iswxdigit(url[i + 1]) && iswxdigit(url[i + 2])) {
                bytes.push_back(static_cast<char>(std::wcstol(url.substr(i + 1, 2).c_str(), nullptr, 16)));
                i += 2;
            } else if (c == L'/') {
                bytes.push_back('\\');
            } else {
                bytes += Utf8(std::wstring(1, c));
            }
        }
        *out = fs::u8path(bytes);
        return true;
    }
    wchar_t path[MAX_PATH * 4];
    DWORD length = static_cast<DWORD>(std::size(path));
    if (url.rfind(L"file:", 0) == 0 && SUCCEEDED(PathCreateFromUrlW(url.c_str(), path, &length, 0))) {
        *out = path;
        return true;
    }
    return false;
}

// The page itself is the only thing WebView2 may open. Anything else is cancelled; a file it was
// about to open is a dropped one (on a WebView2 without the interfaces above).
HRESULT OnNavigationStarting(ICoreWebView2NavigationStartingEventArgs* args) {
    LPWSTR uri = nullptr;
    if (FAILED(args->get_Uri(&uri)) || !uri) return S_OK;
    const std::wstring target = uri;
    CoTaskMemFree(uri);
    // WebView2 gives the address as a URL: a space in the folder's name is %20 there, a letter with
    // an accent is encoded too. So the page is recognised by the file it opens, not by its address
    // (compared as text, a folder such as C:\Recomp Library cancelled the launcher's own page and
    // left the window empty).
    fs::path path;
    const bool isFile = FilePathFromUrl(target, &path);
    if (isFile) {
        const fs::path page = Root() / L"Launcher" / L"index.html";
        std::error_code error;
        if (_wcsicmp(path.lexically_normal().c_str(), page.lexically_normal().c_str()) == 0 ||
            fs::equivalent(path, page, error)) {
            return S_OK;
        }
    }
    args->put_Cancel(TRUE);
    if (isFile) TakeDroppedFile(path);
    return S_OK;
}

void ResizePage() {
    if (!g_controller) return;
    RECT bounds;
    GetClientRect(g_window, &bounds);
    g_controller->put_Bounds(bounds);
}

// WebView2's own loader adds WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS to the command line of the browser
// it starts; OpenWebView2Loader does not, so the launcher passes the variable on itself, as these
// options. The package workflow opens WebView2's DevTools port that way to drop files on the page
// (tools/test_launcher_drop.py); a player never sets it.
class BrowserArguments final : public ICoreWebView2EnvironmentOptions {
public:
    explicit BrowserArguments(std::wstring arguments) : arguments_(std::move(arguments)) {}
    HRESULT STDMETHODCALLTYPE QueryInterface(REFIID riid, void** object) override {
        // Only this first version of the options: a newer one asked for has methods this lacks.
        static const IID kOptionsIid = {0x2fde08a8, 0x1e9a, 0x4766, {0x8c, 0x05, 0x95, 0xa9, 0xce, 0xb9, 0xd1, 0xc5}};
        if (!IsEqualIID(riid, IID_IUnknown) && !IsEqualIID(riid, kOptionsIid)) {
            *object = nullptr;
            return E_NOINTERFACE;
        }
        *object = this;
        AddRef();
        return S_OK;
    }
    ULONG STDMETHODCALLTYPE AddRef() override { return ++references_; }
    ULONG STDMETHODCALLTYPE Release() override {
        const ULONG left = --references_;
        if (left == 0) delete this;
        return left;
    }
    HRESULT STDMETHODCALLTYPE get_AdditionalBrowserArguments(LPWSTR* value) override { return Copy(arguments_, value); }
    HRESULT STDMETHODCALLTYPE put_AdditionalBrowserArguments(LPCWSTR value) override {
        arguments_ = value ? value : L"";
        return S_OK;
    }
    HRESULT STDMETHODCALLTYPE get_Language(LPWSTR* value) override { return Copy(L"", value); }
    HRESULT STDMETHODCALLTYPE put_Language(LPCWSTR) override { return S_OK; }
    // The oldest runtime the launcher works with: WebView2's first release.
    HRESULT STDMETHODCALLTYPE get_TargetCompatibleBrowserVersion(LPWSTR* value) override { return Copy(L"86.0.616.0", value); }
    HRESULT STDMETHODCALLTYPE put_TargetCompatibleBrowserVersion(LPCWSTR) override { return S_OK; }
    HRESULT STDMETHODCALLTYPE get_AllowSingleSignOnUsingOSPrimaryAccount(BOOL* allow) override {
        *allow = FALSE;
        return S_OK;
    }
    HRESULT STDMETHODCALLTYPE put_AllowSingleSignOnUsingOSPrimaryAccount(BOOL) override { return S_OK; }

private:
    static HRESULT Copy(const std::wstring& text, LPWSTR* value) {
        const size_t bytes = (text.size() + 1) * sizeof(wchar_t);
        *value = static_cast<LPWSTR>(CoTaskMemAlloc(bytes));
        if (!*value) return E_OUTOFMEMORY;
        std::memcpy(*value, text.c_str(), bytes);
        return S_OK;
    }
    std::wstring arguments_;
    std::atomic<ULONG> references_{1};
};

void CreatePage() {
    const std::wstring dataFolder = (UserData() / L"Cache" / L"Launcher").wstring();
    BrowserArguments* options = nullptr;
    wchar_t arguments[1024];
    const DWORD length = GetEnvironmentVariableW(L"WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS", arguments, 1024);
    if (length > 0 && length < 1024) options = new BrowserArguments(arguments);
    const HRESULT result = CreateCoreWebView2EnvironmentWithOptions(nullptr, dataFolder.c_str(), options,
        new Callback<ICoreWebView2CreateCoreWebView2EnvironmentCompletedHandler, HRESULT, ICoreWebView2Environment*>(
            [](HRESULT error, ICoreWebView2Environment* environment) -> HRESULT {
                if (FAILED(error) || !environment) return error;
                return environment->CreateCoreWebView2Controller(g_window,
                    new Callback<ICoreWebView2CreateCoreWebView2ControllerCompletedHandler, HRESULT, ICoreWebView2Controller*>(
                        [](HRESULT error, ICoreWebView2Controller* controller) -> HRESULT {
                            if (FAILED(error) || !controller) return error;
                            g_controller = controller;
                            g_controller->AddRef();
                            g_controller->get_CoreWebView2(&g_webview);

                            ICoreWebView2Settings* settings = nullptr;
                            if (SUCCEEDED(g_webview->get_Settings(&settings)) && settings) {
                                settings->put_AreDefaultContextMenusEnabled(FALSE);
                                settings->put_IsZoomControlEnabled(FALSE);
                                settings->put_IsStatusBarEnabled(FALSE);
                                settings->put_AreDevToolsEnabled(FALSE);
                                settings->Release();
                            }

                            EventRegistrationToken token;
                            g_webview->add_WebMessageReceived(
                                new Callback<ICoreWebView2WebMessageReceivedEventHandler, ICoreWebView2*, ICoreWebView2WebMessageReceivedEventArgs*>(
                                    [](ICoreWebView2*, ICoreWebView2WebMessageReceivedEventArgs* args) -> HRESULT {
                                        const std::wstring dropped = DroppedFilePath(args);
                                        if (!dropped.empty()) {
                                            TakeDroppedFile(dropped);
                                            return S_OK;
                                        }
                                        LPWSTR json = nullptr;
                                        if (SUCCEEDED(args->get_WebMessageAsJson(&json)) && json) {
                                            OnPageMessage(json);
                                            CoTaskMemFree(json);
                                        }
                                        return S_OK;
                                    }),
                                &token);
                            g_webview->add_NavigationStarting(
                                new Callback<ICoreWebView2NavigationStartingEventHandler, ICoreWebView2*, ICoreWebView2NavigationStartingEventArgs*>(
                                    [](ICoreWebView2*, ICoreWebView2NavigationStartingEventArgs* args) -> HRESULT {
                                        return OnNavigationStarting(args);
                                    }),
                                &token);

                            ResizePage();
                            const std::wstring page = L"file:///" + (Root() / L"Launcher" / L"index.html").generic_wstring();
                            g_webview->Navigate(page.c_str());
                            return S_OK;
                        }));
            }));
    if (options) options->Release();
    if (FAILED(result)) {
        // No WebView2 runtime: it comes with Windows 11 and current Windows 10; older ones need it.
        ShowLauncher();
        if (MessageBoxW(g_window,
                        L"The launcher needs Microsoft Edge WebView2, which is missing.\n"
                        L"El launcher necesita Microsoft Edge WebView2, que no está instalado.\n\n"
                        L"Open the download page? / ¿Abrir la página de descarga?",
                        L"Trauma Center: Second Opinion", MB_YESNO | MB_ICONWARNING) == IDYES) {
            ShellExecuteW(nullptr, L"open", L"https://developer.microsoft.com/microsoft-edge/webview2/", nullptr, nullptr, SW_SHOWNORMAL);
        }
        DestroyWindow(g_window);
    }
}

LRESULT CALLBACK WindowProc(HWND window, UINT message, WPARAM wParam, LPARAM lParam) {
    switch (message) {
    case WM_SIZE:
        ResizePage();
        return 0;
    case WM_TIMER:
        // A Wii Remote paired or forgotten outside the launcher shows on the Controls screen.
        if (g_webview && !g_prep.running && !g_pairing && !g_hidden) {
            static int last = -1;
            const auto [bluetooth, paired] = WiiRemoteState();
            const int now = (bluetooth ? 1 : 0) + (paired ? 2 : 0);
            if (now != last) {
                if (last != -1) PostToPage(StateJson());
                last = now;
            }
        }
        return 0;
    case WM_APP_POST: {
        std::unique_ptr<std::wstring> json(reinterpret_cast<std::wstring*>(lParam));
        if (g_webview) g_webview->PostWebMessageAsJson(json->c_str());
        return 0;
    }
    case WM_APP_SHOW:
        ShowLauncher();
        return 0;
    case WM_APP_PAIRED:
        g_pairing = false;
        PostToPage(std::wstring(L"{\"type\":\"wii\",\"state\":\"") + (wParam > 0 ? L"connected" : L"failed") + L"\"}");
        PostToPage(StateJson());
        return 0;
    case WM_APP_DONE: {
        g_prep.running = false;
        CloseHandle(g_prep.process);
        CloseHandle(g_prep.job);
        g_prep.process = g_prep.job = nullptr;
        const bool ok = wParam == 0 && !g_prep.cancelled;
        std::wstring error;
        { std::lock_guard lock(g_prep.errorLock); error = g_prep.error; }
        PostToPage(StateJson());
        PostToPage(std::wstring(L"{\"type\":\"finished\",\"ok\":") + (ok ? L"true" : L"false") + L",\"cancelled\":" +
                   (g_prep.cancelled ? L"true" : L"false") + L",\"error\":" + JsonString(ok ? L"" : error) + L"}");
        if (ok && g_prep.startGameAfter) StartGame();
        else ShowLauncher();
        return 0;
    }
    case WM_DESTROY:
        CancelPreparation();
        if (g_controller) g_controller->Close();
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(window, message, wParam, lParam);
}

} // namespace

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE, PWSTR, int show) {
    SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED);
    WriteFirstConfig();
    WriteFirstKeyboard();
    ReadOldDisc();

    // RecompLauncher's setup step and Play (see PrepareWithoutWindow).
    int argumentCount = 0;
    wchar_t** arguments = CommandLineToArgvW(GetCommandLineW(), &argumentCount);
    bool prepare = false, play = false;
    std::wstring disc;
    for (int i = 1; i < argumentCount; ++i) {
        const std::wstring argument = arguments[i];
        if (argument == L"--prepare") prepare = true;
        else if (argument == L"--play") play = true;
        else if (argument.rfind(L"--game=", 0) == 0) disc = argument.substr(7);
        else if (argument == L"--game" && i + 1 < argumentCount) disc = arguments[++i];
    }
    LocalFree(arguments);
    if (prepare) return PrepareWithoutWindow(disc);
    if (play) {
        const int exitCode = PlayWithoutWindow();
        if (exitCode >= 0) return exitCode;
    }

    // A package unzipped only in part (an unzip stopped halfway) has this program but not its page.
    if (!fs::exists(Root() / L"Launcher" / L"index.html")) {
        MessageBoxW(nullptr,
                    L"The package is not fully unzipped: the Launcher folder is missing. Unzip it again.\n"
                    L"El paquete no está descomprimido del todo: falta la carpeta Launcher. Descomprímelo otra vez.",
                    L"Trauma Center: Second Opinion", MB_OK | MB_ICONWARNING);
        return 1;
    }

    WNDCLASSW windowClass{};
    windowClass.lpfnWndProc = WindowProc;
    windowClass.hInstance = instance;
    windowClass.hCursor = LoadCursorW(nullptr, IDC_ARROW);
    windowClass.hIcon = LoadIconW(instance, MAKEINTRESOURCEW(1));
    windowClass.hbrBackground = CreateSolidBrush(RGB(0x2a, 0x2a, 0x2e));
    windowClass.lpszClassName = L"TraumaCenterSecondOpinionLauncher";
    RegisterClassW(&windowClass);

    // The page is drawn at 960 x 600; the window is that size times the screen's scale, made smaller
    // to fit on small screens, and centred.
    RECT work;
    SystemParametersInfoW(SPI_GETWORKAREA, 0, &work, 0);
    const double dpiScale = GetDpiForSystem() / 96.0;
    const double fit = std::min({1.0, (work.right - work.left) * 0.92 / (960 * dpiScale), (work.bottom - work.top) * 0.92 / (600 * dpiScale)});
    const int width = static_cast<int>(960 * dpiScale * fit), height = static_cast<int>(600 * dpiScale * fit);
    g_window = CreateWindowExW(0, windowClass.lpszClassName, L"Trauma Center: Second Opinion",
                               WS_POPUP | WS_MINIMIZEBOX | WS_SYSMENU,
                               work.left + (work.right - work.left - width) / 2, work.top + (work.bottom - work.top - height) / 2,
                               width, height, nullptr, nullptr, instance, nullptr);

    // "Open the game directly": with the disc's game prepared and Shift not held, the window stays
    // hidden while play.ps1 checks the game, and the game starts.
    const ConfigFile config = ConfigFile::Load();
    const DiscKind* current = DiscList::Load().Current();
    const bool shiftHeld = (GetAsyncKeyState(VK_SHIFT) & 0x8000) != 0;
    g_hidden = config.Get("launcher", "skip_launcher").value_or("false") == "true" && current && IsBuilt(*current) && !shiftHeld;
    if (!g_hidden) ShowWindow(g_window, show);
    CreatePage();
    if (g_hidden) StartPreparation(true, CurrentDiscArgument());
    SetTimer(g_window, 1, 3000, nullptr);

    MSG message;
    while (GetMessageW(&message, nullptr, 0, 0)) {
        TranslateMessage(&message);
        DispatchMessageW(&message);
    }
    CoUninitialize();
    return 0;
}
