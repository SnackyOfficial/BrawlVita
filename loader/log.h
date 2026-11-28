#ifndef BV_LOG_H
#define BV_LOG_H

#include <stdarg.h>

/* update 199 (user 2026-11-22): the dev app (CMake BV_DEV_APP, title BRVT00002) keeps its own config, saves, logs and fs in
 * ux0:data/BrawlVitaDev, so the released version (BRVT00001, ux0:data/BrawlVita) stays installed next to it. The game files
 * (assets/, lib/) are always read from BV_GAME_DIR, so they are not copied. */
#ifndef BV_DATA_DIR
#define BV_DATA_DIR "ux0:data/BrawlVita"
#endif
#define BV_GAME_DIR "ux0:data/BrawlVita"

void bv_log_init(const char *path);
void bv_log(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
void bv_logv(const char *fmt, va_list ap);

/* verbosity of the per-call API trace of the shims (0 = off, 1 = notable, 2 = everything) */
extern int bv_trace_level;

#define BV_TRACE(lvl, ...) do { if (bv_trace_level >= (lvl)) bv_log(__VA_ARGS__); } while (0)

#endif
