#include "matrix.h"
#include "quantum.h"
#include "print.h"

#define COL_SHIFTER ((uint16_t)1)

#define ENC_ROW 3
#define ENC_A_COL 2
#define ENC_B_COL 4
#define ENC_BUTTON_COL 0

// Encoder rotation debouncing and sensitivity
#define ENCODER_ROTATION_DEBOUNCE_MS 5    // Minimum time between rotation detections
#define ENCODER_RESOLUTION 4              // Steps per detent (1, 2, or 4 - try 2 first, then 4 for less sensitive)
#define ENCODER_BUTTON_DEBOUNCE_MS 20

// Encoder state tracking
static uint8_t encoder_state = 0;         // Quadrature state (0-3)
static int8_t encoder_pulses = 0;         // Accumulated pulses
static uint32_t last_rotation_time = 0;   // Last valid rotation timestamp
static bool debounced_pressed = false;    // Button debounced state
static bool last_raw_pressed = false;     // Button raw state
static uint32_t last_debounce_time = 0;   // Button debounce timestamp

// Quadrature decoder lookup table
// Each encoder has 4 states, indexed by [old_state][new_state]
// Returns: 0 = no change, 1 = CW, -1 = CCW, 2 = invalid transition
static const int8_t encoder_lut[4][4] = {
    { 0, -1,  1,  2},  // 00 -> 00, 01, 10, 11
    { 1,  0,  2, -1},  // 01 -> 00, 01, 10, 11
    {-1,  2,  0,  1},  // 10 -> 00, 01, 10, 11
    { 2,  1, -1,  0},  // 11 -> 00, 01, 10, 11
};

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
    
    // === Button handling (debounced) ===
    bool raw_pressed = encoder_row & (COL_SHIFTER << ENC_BUTTON_COL);

    if (raw_pressed != last_raw_pressed) {
        last_debounce_time = now;
        last_raw_pressed = raw_pressed;
    }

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
    
    // === Rotation handling (with debouncing and resolution control) ===
    bool colA = encoder_row & (COL_SHIFTER << ENC_A_COL);
    bool colB = encoder_row & (COL_SHIFTER << ENC_B_COL);
    
    // Read current AB state (0-3)
    uint8_t new_state = (colA ? 1 : 0) | (colB ? 2 : 0);
    
    // Only process if state actually changed
    if (new_state != encoder_state) {
        // Debounce: ignore rapid changes
        if ((now - last_rotation_time) < ENCODER_ROTATION_DEBOUNCE_MS) {
            // Too soon, ignore this change
            current_matrix[ENC_ROW] = 0;
            return;
        }
        
        // Save old state for logging
        uint8_t old_state = encoder_state;
        
        // Look up the direction from the state transition
        int8_t direction = encoder_lut[encoder_state][new_state];
        encoder_state = new_state;
        
        if (direction == 1 || direction == -1) {
            // Valid transition
            encoder_pulses += direction;
            last_rotation_time = now;
            
            // Check if we've accumulated enough pulses for one detent
            if (encoder_pulses >= ENCODER_RESOLUTION) {
                turned(true);  // Clockwise
                encoder_pulses = 0;
                uprintf("[%lu ms] Encoder CW (%d->%d, pulses reset)\n", now, old_state, new_state);
            } else if (encoder_pulses <= -ENCODER_RESOLUTION) {
                turned(false);  // Counter-clockwise
                encoder_pulses = 0;
                uprintf("[%lu ms] Encoder CCW (%d->%d, pulses reset)\n", now, old_state, new_state);
            }
            // Intermediate pulses are accumulated silently
        } else if (direction == 2) {
            // Invalid transition - reset to prevent accumulation
            uprintf("[%lu ms] Encoder INVALID: %d->%d (pulses cleared)\n", now, old_state, new_state);
            encoder_pulses = 0;
        }
    }
    
    current_matrix[ENC_ROW] = 0;
}
