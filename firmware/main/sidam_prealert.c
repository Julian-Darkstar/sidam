#include "sidam_prealert.h"
#include <stdio.h>
#include <string.h>

void sidam_prealert_update(sidam_prealert_t *s, uint64_t now)
{
    if (now < s->deadline_ms) return;
    if (s->phase == SIDAM_PRE) s->phase = SIDAM_ALERT;
    else if (s->phase == SIDAM_CANCELLED) s->phase = SIDAM_WATCH;
}
static bool matches_id(const char *text, uint32_t expected)
{
    size_t n = strlen(text);
    if (!n || n > 6) return false;
    uint32_t value = 0;
    for (size_t i = 0; i < n; ++i) {
        if (text[i] < '0' || text[i] > '9') return false;
        value = value * 10 + (unsigned)(text[i] - '0');
    }
    return value == expected;
}
bool sidam_prealert_command(sidam_prealert_t *s, const char *cmd, uint64_t now)
{
    // El reloj se evalúa antes de cancelar: al vencer, la cancelación es tardía.
    sidam_prealert_update(s, now);
    if (!strcmp(cmd, "SIM")) {
        if (s->phase != SIDAM_WATCH && s->phase != SIDAM_CANCELLED) return false;
        s->id = s->id % 999999 + 1;
        s->phase = SIDAM_PRE;
        s->detector_source = false;
        s->synthetic_source = false;
        s->soft_source = false;
        s->deadline_ms = now + SIDAM_CANCEL_WINDOW_MS;
        return true;
    }
    if (!strncmp(cmd, "CANCEL:", 7) && matches_id(cmd + 7, s->id)) {
        if (s->phase == SIDAM_CANCELLED) return true; // Reintento idempotente.
        if (s->phase != SIDAM_PRE) return false;
        s->phase = SIDAM_CANCELLED;
        s->deadline_ms = now + 2000;
        return true;
    }
    if (!strncmp(cmd, "RESET:", 6) && matches_id(cmd + 6, s->id)) {
        if (s->phase != SIDAM_ALERT) return false;
        s->phase = SIDAM_WATCH;
        return true;
    }
    return false;
}
bool sidam_prealert_format(sidam_prealert_t *s, uint64_t now, char *out, size_t size)
{
    sidam_prealert_update(s, now);
    const char *name = s->phase == SIDAM_PRE ? "PRE" :
                       s->phase == SIDAM_CANCELLED ? "CANCEL" :
                       s->phase == SIDAM_ALERT ? "ALERT" : "WATCH";
    unsigned seconds = s->phase == SIDAM_PRE ? (unsigned)((s->deadline_ms-now+999)/1000) : 0;
    int count = snprintf(out, size, "%c:%u:%s:%u", s->soft_source ? 'E' : s->synthetic_source ? 'T' : s->detector_source ? 'D' : 'S', (unsigned)s->id, name, seconds);
    return count >= 0 && (size_t)count < size;
}

bool sidam_prealert_trigger(sidam_prealert_t *s,uint64_t now) {
 sidam_prealert_update(s,now);
 if(s->phase!=SIDAM_WATCH)return false;
 s->id=s->id%999999+1;s->phase=SIDAM_PRE;s->detector_source=true;s->synthetic_source=false;s->soft_source=false;
 s->deadline_ms=now+SIDAM_CANCEL_WINDOW_MS;return true;
}

bool sidam_prealert_trigger_synthetic(sidam_prealert_t *s,uint64_t now) {
 if(!sidam_prealert_trigger(s,now))return false;
 s->detector_source=false;s->synthetic_source=true;return true;
}

bool sidam_prealert_trigger_soft(sidam_prealert_t *s,uint64_t now) {
 if(!sidam_prealert_trigger(s,now))return false;
 s->soft_source=true;return true;
}
