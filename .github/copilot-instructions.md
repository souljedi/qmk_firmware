# QMK Firmware - Copilot Instructions

This document helps AI assistants work effectively with the QMK firmware codebase.

## Build, Test, and Lint Commands

### Building Firmware

**Build a specific keyboard/keymap:**
```bash
make <keyboard>:<keymap>
# Example: make planck/rev6:default
```

**Build and flash:**
```bash
make <keyboard>:<keymap>:flash
# Or use QMK CLI (preferred):
qmk flash -kb <keyboard> -km <keymap>
```

**Build all keymaps for a keyboard:**
```bash
make <keyboard>:all
```

**Directory-aware compilation:**
```bash
# In a keyboard or keymap directory:
qmk compile
# Or with keymap argument:
qmk compile -km <keymap>
```

**Clean build artifacts:**
```bash
make clean          # Clean .build directory
make distclean      # Also remove .hex, .bin, .uf2 files
```

### Testing

**Run all tests:**
```bash
make test:all
```

**Run specific tests:**
```bash
make test:<test_name>
# Example: make test:tap_hold_configurations
```

**Run tests with debugging:**
```bash
make test:all DEBUG=1
```

**List available tests:**
```bash
make list-tests
```

Test executables are in `.build/test/` and can be run with GDB.

### Linting and Formatting

**C code formatting (clang-format):**
```bash
# Format is applied via .clang-format config
clang-format -i -style=file <file.c>
```

Wrap code that shouldn't be formatted:
```c
// clang-format off
LAYOUT_macro(...)
// clang-format on
```

**Python formatting (yapf):**
```bash
yapf -i <file.py>
```

**Python linting (flake8):**
```bash
flake8 <file.py>
```

Note: Line length limits are relaxed for QMK (E501 ignored).

### QMK CLI Commands

**Setup QMK environment:**
```bash
qmk setup
```

**List keyboards:**
```bash
qmk list-keyboards
```

**Find keyboards by criteria:**
```bash
qmk find -f 'processor=STM32F411'
qmk find -f 'processor=STM32F411' -f 'features.rgb_matrix=true'
```

**Format info.json:**
```bash
qmk format-json -i keyboards/<keyboard>/info.json
```

**Connect to keyboard console (for debugging):**
```bash
qmk console  # Requires CONSOLE_ENABLE=yes
```

## High-Level Architecture

### Directory Structure

```
qmk_firmware/
├── keyboards/          # Board-specific implementations
│   └── <vendor>/
│       └── <keyboard>/
│           ├── info.json      # Hardware/layout metadata (PRIMARY CONFIG)
│           ├── rules.mk       # Build options
│           ├── config.h       # C preprocessor defines
│           ├── <keyboard>.c   # Board initialization code
│           ├── <keyboard>.h   # Deprecated: moved to info.json
│           └── keymaps/       # User keymaps
│               └── <keymap>/
│                   ├── keymap.c
│                   ├── rules.mk  (optional)
│                   └── config.h  (optional)
├── layouts/           # Community layouts (e.g., 60_ansi, ortho_4x4)
│   └── community/
│       └── <layout>/
│           └── <keymap>/
├── users/             # Userspace: shared code across keymaps (local only)
├── quantum/           # Core QMK functionality
│   ├── keyboard.c     # Main loop and matrix scanning
│   ├── action*.c      # Keycode processing pipeline
│   ├── process_keycode/ # Feature-specific key processing
│   └── keymap_extras/ # International layout support
├── tmk_core/          # Low-level keyboard matrix/USB code (TMK heritage)
├── platforms/         # Platform-specific code (AVR, ARM/ChibiOS, RP2040)
├── drivers/           # Hardware drivers (RGB, OLED, sensors, etc.)
├── builddefs/         # Build system internals
└── data/              # JSON schemas, mappings, constants
    ├── schemas/       # info.json validation
    └── mappings/      # config.h/rules.mk ↔ info.json mappings
```

### Data-Driven Configuration

QMK is migrating from `config.h`/`rules.mk` to `info.json` as the single source of truth:

- **info.json**: Hardware metadata (matrix, pins, features, layouts)
  - Validated by `data/schemas/keyboard.jsonschema`
  - Generates `config.h` and `rules.mk` at compile time
  - Used by QMK Configurator and QMK API
  - **Always run `qmk format-json -i` before committing**

- **config.h**: C defines (legacy, being phased out)
  - Still needed for keyboard-specific initialization
  - Should only contain what cannot be in info.json

- **rules.mk**: Build feature toggles (legacy, being phased out)
  - Common options: `BOOTMAGIC_ENABLE`, `MOUSEKEY_ENABLE`, `CONSOLE_ENABLE`, etc.
  - Set to `yes` to enable, `no` to disable

### The Main Loop

Entry point: `quantum/main.c::main()`

1. **Platform initialization** (`platform_setup()`, `protocol_setup()`)
   - USB initialization
   - Hardware peripherals setup

2. **Main loop** (`while(true)`)
   - `protocol_task()` → `keyboard_task()`
   - Matrix scanning (detects keypresses)
   - LED status updates
   - Feature processing

3. **Matrix scanning** (core function, runs 10+ times/second)
   - Detects physical key state changes
   - Returns matrix array (0 = released, 1 = pressed)
   - Compared with previous state to generate key events

4. **Keycode pipeline**
   - Matrix position → LAYOUT macro → keycode
   - `process_record_user()` / `process_record_kb()` hooks
   - Feature processing in `quantum/process_keycode/`
   - Action dispatching in `quantum/action.c`

### LAYOUT Macros and Physical Layout

LAYOUT macros map physical key positions to matrix positions:

```c
// Defined in info.json as "layouts"
#define LAYOUT( \
    k00, k01, k02, \
    k10, k11, k12 \
) { \
    { k00, k01,   k02   }, \
    { k10, k11,   k12   }, \
    { KC_NO, KC_NO, KC_NO }  /* No physical keys here */
}
```

Keymaps use these macros:
```c
const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {
    [0] = LAYOUT(
        KC_Q,    KC_W,    KC_E,
        KC_A,    KC_S,    KC_D
    )
};
```

**Community Layouts**: Shared layouts (e.g., `LAYOUT_ortho_4x12`, `LAYOUT_tkl_ansi`)
- Defined in `layouts/community/`
- Allow keymaps to work across multiple keyboards
- Must be declared in keyboard's info.json

### Callback Hooks

Functions suffixed `_kb()` or `_user()`:
- `_kb()`: Keyboard-level implementation (in `keyboards/*/`)
- `_user()`: Keymap-level override (in `keymaps/*/keymap.c`)
- Both must return `bool` (true = continue processing, false = stop)

Common hooks:
```c
bool process_record_user(uint16_t keycode, keyrecord_t *record);
void keyboard_post_init_user(void);
void matrix_scan_user(void);
layer_state_t layer_state_set_user(layer_state_t state);
bool encoder_update_user(uint8_t index, bool clockwise);
```

## Key Conventions

### C Code Style

- **4 spaces** for indentation (soft tabs)
- **Modified One True Brace Style**:
  - Opening brace: end of line
  - Closing brace: aligned with opening statement
  - Always include optional braces
- **`#pragma once`** for header guards (not `#ifndef`)
- **Long lines OK** - no fixed width limit (but wrap if needed ~76 cols)
- **C-style comments** `/* */` preferred
  - Explain *why*, not *what*
  - Don't state the obvious
- **clang-format** is configured but NOT applied automatically

### Python Code Style

- **4 spaces** for indentation
- **yapf** formatter configured in `setup.cfg`
- **256 character** line limit
- **flake8** linting (E501 ignored for long lines)
- Tests in `lib/python/qmk/tests/` (run with `nose2`)

### File and Directory Naming

- **Lowercase only** for new directories and filenames
  - Exception: upstream sources (LUFA, ChibiOS)
  - Exception: consistency with existing core files (rare)
- Keyboard names in kebab-case: `my-keyboard` not `my_keyboard`

### License Headers

All `.c` and `.h` files need GPL2+ license headers:
```c
/* Copyright 2024 Your Name (@github_username)
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
```

Simple `rules.mk` files don't need headers.

### Git Workflow

- **Never commit to your `master` branch**
- Create feature branches for all work
- Keep PRs small and focused (one feature/keyboard at a time)
- Fix merge conflicts before opening PR
- Run `qmk format-json -i` on info.json files

### Keyboard Development

**info.json** (primary configuration):
- Required fields: `keyboard_name`, `maintainer`, `manufacturer`, `url`, `usb` (vid/pid), `processor`, `bootloader`
- Run `qmk format-json -i` before committing
- Use data-driven features where possible (matrix, features, LEDs, etc.)

**Default keymap requirements**:
- Must be "pristine" - no custom keycodes, no advanced features
- Use encoder map feature, not `encoder_update_user()`
- Don't enable VIA (create separate `via` keymap instead)

**rules.mk conventions**:
- Remove size comments `(-/+size)`
- Don't redefine defaults from `builddefs/mcu_selection.mk`
- Don't enable keymap-only features (`COMBO_ENABLE`, `ENCODER_MAP_ENABLE`)

**Deprecated patterns**:
- Don't define LAYOUT macros in `.h` files (use info.json)
- Don't use `matrix_init_board()` (use `keyboard_pre_init_kb()`)
- Don't include `config_common.h`
- Don't define `MATRIX_ROWS`/`MATRIX_COLS` in config.h (use info.json)

### Feature-Specific Notes

**Custom keycodes**: Start enum at `QK_USER`
```c
enum custom_keycodes {
    MY_KEYCODE = QK_USER,
    MY_OTHER_KEYCODE
};
```

**Layers**: Use enums, not `#define`
```c
enum layer_names {
    _BASE,
    _LOWER,
    _RAISE
};
```

**Timing**: Use QMK abstractions
- `wait_ms()` not `_delay_ms()`
- `timer_read()` / `timer_read32()` for timing

**GPIO**: Use QMK abstractions, not low-level AVR/ARM functions
- See `platforms/` for available APIs

**Debouncing**: Configure in info.json or rules.mk
- Default: `sym_defer_g`
- Options: `sym_eager_pk`, `asym_eager_defer_pk`, etc.

### Testing and CI

Unit tests use Google Test (C++ wrapper around C code):
```cpp
extern "C" {
    #include "quantum.h"
    // Your C includes here
}
```

Tests go in `<feature>/tests/` with:
- `testlist.mk` - defines test groups
- `rules.mk` - defines sources and options
- `test_*.cpp` - actual test code

See `quantum/sequencer/tests/` for examples.

## QMK Targets

Common make targets:
- `<keyboard>:<keymap>` - compile
- `<keyboard>:<keymap>:flash` - compile and flash
- `<keyboard>:all` - compile all keymaps
- `all:all` - compile everything (runs from `make` with no args)
- `<keyboard>:list-keymaps` - list available keymaps
- `clean` - clean build directory
- `distclean` - clean + remove hex/bin/uf2 files

Useful make flags:
- `COLOR=false` - disable color output
- `SILENT=true` - suppress most output
- `VERBOSE=true` - show full gcc commands
- `-j<n>` - parallel compilation (e.g., `-j8`)

## Platform Support

QMK supports multiple MCU families:
- **AVR**: atmega32u4 and others (LUFA USB stack)
- **ARM**: STM32, NRF52, etc. (ChibiOS)
- **RP2040**: Raspberry Pi Pico

Platform-specific code in `platforms/<platform>/` and `tmk_core/protocol/<protocol>/`

## External Documentation

- Main docs: https://docs.qmk.fm
- Contributing guide: `docs/contributing.md`
- C conventions: `docs/coding_conventions_c.md`
- Python conventions: `docs/coding_conventions_python.md`
- PR checklist: `docs/pr_checklist.md`
- Understanding QMK: `docs/understanding_qmk.md`
- Data-driven config: `docs/data_driven_config.md`
- Unit testing: `docs/unit_testing.md`

## Important Notes

- **Userspace submissions** (`users/`) no longer accepted upstream (but feature still works locally)
- **Keymap submissions** no longer accepted (except vendor default/via keymaps)
- **VIA json files** belong in VIA repository, not QMK
- **Wireless keyboards** require wireless source code in PR (GPL2+ compliance)
- **Core changes** must target `develop` branch (not `master`)
- **Keyboard moves/refactors** must go through `develop` and update `data/mappings/keyboard_aliases.hjson`
