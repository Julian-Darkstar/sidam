#include "sidam_button.h"
#include <stdio.h>
bool sidam_button_step(sidam_button_t *b, bool low)
{
    if (!b->started) {
        // Si arranca presionado (o en corto a GND) no se interpreta como pulsacion.
        b->started = true; b->pressed = low; b->stuck_at_start = low;
        b->low_count = b->high_count = 0;
        return false;
    }
    if (low) {
        b->high_count = 0;
        if (b->low_count < 255) b->low_count++;
        if (!b->pressed && b->low_count >= SIDAM_BUTTON_STABLE_POLLS) { b->pressed = true; return true; }
    } else {
        b->low_count = 0;
        if (b->high_count < 255) b->high_count++;
        if (b->pressed && b->high_count >= SIDAM_BUTTON_STABLE_POLLS) { b->pressed = false; b->stuck_at_start = false; }
    }
    return false;
}
sidam_button_result_t sidam_button_apply(sidam_prealert_t *s, uint64_t now)
{
    sidam_prealert_update(s, now);
    if (s->phase == SIDAM_CANCELLED) return SIDAM_BUTTON_ALREADY_CANCELLED;
    if (s->phase != SIDAM_PRE && s->phase != SIDAM_ALERT) return SIDAM_BUTTON_NO_PREALERT;
    const bool alert = s->phase == SIDAM_ALERT;
    char command[16];
    snprintf(command, sizeof command, "%s:%u", alert ? "RESET" : "CANCEL", (unsigned)s->id);
    if (!sidam_prealert_command(s, command, now)) return SIDAM_BUTTON_NO_PREALERT;
    return alert ? SIDAM_BUTTON_RESET : SIDAM_BUTTON_CANCELLED;
}
