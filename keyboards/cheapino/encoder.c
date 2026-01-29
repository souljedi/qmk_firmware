#include "matrix.h"
#include "quantum.h"
#include "print.h"

#define COL_SHIFTER ((uint16_t)1)

#define ENC_ROW 3
#define ENC_A_COL 2
#define ENC_B_COL 4
#define ENC_BUTTON_COL 0
// #define DEBOUNCE 10 // milliseconds, try 5–20 for encoders

static bool colABPressed   = false;
// static bool encoderPressed = false;
// static bool last_encoder_pressed = false;
static bool debounced_pressed = false;        // Last debounced state
static bool last_raw_pressed = false;         // Last raw (undebounced) state
static uint32_t last_debounce_time = 0;
#define ENCODER_BUTTON_DEBOUNCE_MS 20

void clicked(void) {
    if (IS_LAYER_ON(6)) {
        tap_code(KC_MPLY);
    } else {
       tap_code16(KC_LALT); // First tap of Option key
       tap_code16(KC_LALT); // Second tap of Option key
    }
}

void turned(bool clockwise) {
    if (IS_LAYER_ON(6)) {
        tap_code(clockwise ? KC_VOLU : KC_VOLD);
    } else if (IS_LAYER_ON(4)) {
        tap_code16(clockwise ? KC_RIGHT : KC_LEFT);
    } else if (IS_LAYER_ON(5)) {
        tap_code16(clockwise ? KC_DOWN : KC_UP);
    } else if (IS_LAYER_ON(9)) {
        tap_code16(clockwise ? LGUI(KC_Y) : LGUI(KC_Z));
    } else {
        tap_code16(clockwise ? KC_PGDN : KC_PGUP);
    }
}

void fix_encoder_action(matrix_row_t current_matrix[]) {
    matrix_row_t encoder_row = current_matrix[ENC_ROW];
    uint32_t now = timer_read32();
    bool raw_pressed = encoder_row & (COL_SHIFTER << ENC_BUTTON_COL);

    // If raw state changes, reset debounce timer
    if (raw_pressed != last_raw_pressed) {
        last_debounce_time = now;
        last_raw_pressed = raw_pressed;
    }

    // Only accept new state if it has been stable for debounce period
    if ((now - last_debounce_time) > ENCODER_BUTTON_DEBOUNCE_MS) {
        if (debounced_pressed != raw_pressed) {
            debounced_pressed = raw_pressed;
            if (debounced_pressed) {
                uprintf("[%lu ms] Encoder button pressed\n", now);
            } else {
                uprintf("[%lu ms] Encoder button released\n", now);
                clicked();
            }
        }
    }
    // Check which way the encoder is turned:
    bool colA = encoder_row & (COL_SHIFTER << ENC_A_COL);
    bool colB = encoder_row & (COL_SHIFTER << ENC_B_COL);

    if (colA && colB) {
        colABPressed = true;
    } else if (colA) {
        if (colABPressed) {
            // A+B followed by A means clockwise
            colABPressed = false;
            turned(true);
        }
    } else if (colB) {
        if (colABPressed) {
            // A+B followed by B means counter-clockwise
            colABPressed = false;
            turned(false);
        }
    }
    current_matrix[ENC_ROW] = 0;
}
