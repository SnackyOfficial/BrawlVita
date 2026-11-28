/* update 196 (user: "an inbox notification whenever a new version is available"): one HTTPS request to the public GitHub API at boot, in a
 * low-priority background thread, then the network is shut down again. Nothing about the player is sent (generic User-Agent, no query
 * data). The newest release tag is cached in ux0:data/BrawlVita/update.txt, so the inbox entry also shows without Wi-Fi at the next start.
 * offline_b.c asks bv_update_info() before every 24101 and lists 'NEW VERSION AVAILABLE' when that tag is newer than this build.
 * Config update_check=0 turns the request off (the cached tag is still used). */
#include <psp2/sysmodule.h>
#include <psp2/net/net.h>
#include <psp2/net/netctl.h>
/* run 276: SceHttp failed the TLS handshake with GitHub (0x80431075 = SSL error); the SDK's libcurl does not link with its OpenSSL.
 * mbedTLS 3.6 (TLS 1.2, SNI) over newlib sockets instead; randomness from newlib getentropy. */
#include <mbedtls/net_sockets.h>
#include <mbedtls/ssl.h>
#include <mbedtls/entropy.h>
#include <mbedtls/ctr_drbg.h>
#include <psa/crypto.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <psp2/kernel/threadmgr.h>
#include <psp2/io/fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "log.h"

#define UPD_URL "https://api.github.com/repos/SnackyOfficial/BrawlVita/releases?per_page=1"   /* newest release, pre-releases included */
#define UPD_CACHE BV_DATA_DIR "/update.txt"
#define UPD_THIS 200            /* this build: 0.2.0 as maj * 10000 + min * 100 + patch */

int bv_update_check = 1;        /* config update_check */
static char g_tags[2][32];      /* newest release tag known (cache or network): two buffers, the thread fills the other one, then flips g_cur */
static long g_seens[2];         /* unix time it was first seen */
static volatile int g_cur;
#define g_tag g_tags[g_cur]
#define g_seen g_seens[g_cur]

static int ver_value(const char *t) {   /* "v0.3-beta" -> 300, "v1.2.3" -> 10203; -1 when there is no number */
    int part[3] = {0, 0, 0}, k = 0, any = 0;
    for (const char *p = t; *p && k < 3; p++) {
        if (*p >= '0' && *p <= '9') { part[k] = part[k] * 10 + (*p - '0'); any = 1; }
        else if (*p == '.' && any) k++;
        else if (any) break;
    }
    return any ? part[0] * 10000 + part[1] * 100 + part[2] : -1;
}

int bv_update_info(const char **tag, long *since) {
    if (!g_tag[0]) return 0;
    int v = ver_value(g_tag);
    if (v <= UPD_THIS) return 0;
    if (tag) *tag = g_tag;
    if (since) *since = g_seen;
    return 1000 + v;    /* inbox entry id: a new id per version, so every new release is NEW again */
}

static void cache_read(void) {
    SceUID fd = sceIoOpen(UPD_CACHE, SCE_O_RDONLY, 0);
    if (fd < 0) return;
    char b[128];
    int n = sceIoRead(fd, b, sizeof b - 1);
    sceIoClose(fd);
    if (n <= 0) return;
    b[n] = 0;
    char t[32] = {0};
    long s = 0;
    if (sscanf(b, "tag=%31s seen=%ld", t, &s) >= 1) { snprintf(g_tag, sizeof g_tag, "%s", t); g_seen = s; }
}

static void cache_write(void) {
    char b[96];
    int n = snprintf(b, sizeof b, "tag=%s\nseen=%ld\n", g_tag, g_seen);
    SceUID fd = sceIoOpen(UPD_CACHE, SCE_O_WRONLY | SCE_O_CREAT | SCE_O_TRUNC, 0666);
    if (fd < 0) return;
    sceIoWrite(fd, b, (SceSize)n);
    sceIoClose(fd);
}

/* the first "tag_name": "..." in the reply */
static int find_tag(const char *j, char *out, size_t cap) {
    const char *p = strstr(j, "\"tag_name\"");
    if (!p) return 0;
    p = strchr(p + 10, ':');
    if (!p) return 0;
    p = strchr(p, '"');
    if (!p) return 0;
    p++;
    size_t n = 0;
    while (*p && *p != '"' && n + 1 < cap) out[n++] = *p++;
    out[n] = 0;
    return n > 0;
}

/* only letters, digits and . - _ survive: the tag is shown in the inbox, and the server certificate is not checked (no CA bundle) */
static void tag_clean(char *t) {
    char *o = t;
    for (const char *q = t; *q; q++)
        if ((*q >= '0' && *q <= '9') || (*q >= 'a' && *q <= 'z') || (*q >= 'A' && *q <= 'Z') || *q == '.' || *q == '-' || *q == '_') *o++ = *q;
    *o = 0;
}

#define UPD_HOST "api.github.com"
#define UPD_PATH "/repos/SnackyOfficial/BrawlVita/releases?per_page=1"

/* GET https://UPD_HOST UPD_PATH into out (headers + body, NUL-terminated, at most cap bytes); returns the HTTP status or a negative step code */
static int https_get(char *out, int cap) {
    mbedtls_net_context fd;
    mbedtls_ssl_context ssl;
    mbedtls_ssl_config conf;
    mbedtls_entropy_context ent;
    mbedtls_ctr_drbg_context drbg;
    int r, n = 0, status = -1;
    out[0] = 0;
    mbedtls_net_init(&fd);
    mbedtls_ssl_init(&ssl);
    mbedtls_ssl_config_init(&conf);
    mbedtls_entropy_init(&ent);
    mbedtls_ctr_drbg_init(&drbg);
    if ((r = (int)psa_crypto_init()) != 0) { bv_log("update check: psa_crypto_init %d", r); status = -2; goto done; }
    if ((r = mbedtls_ctr_drbg_seed(&drbg, mbedtls_entropy_func, &ent, (const unsigned char *)"bv-upd", 6)) != 0) { bv_log("update check: drbg seed -0x%04x", -r); status = -3; goto done; }
    if ((r = mbedtls_net_connect(&fd, UPD_HOST, "443", MBEDTLS_NET_PROTO_TCP)) != 0) { bv_log("update check: connect -0x%04x", -r); status = -4; goto done; }
    {
        struct timeval tv = {10, 0};
        setsockopt(fd.fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
        setsockopt(fd.fd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof tv);
    }
    if ((r = mbedtls_ssl_config_defaults(&conf, MBEDTLS_SSL_IS_CLIENT, MBEDTLS_SSL_TRANSPORT_STREAM, MBEDTLS_SSL_PRESET_DEFAULT)) != 0) { status = -5; goto done; }
    mbedtls_ssl_conf_authmode(&conf, MBEDTLS_SSL_VERIFY_NONE);   /* no CA bundle on the Vita; the tag is sanitised (tag_clean) */
    mbedtls_ssl_conf_rng(&conf, mbedtls_ctr_drbg_random, &drbg);
    mbedtls_ssl_conf_max_tls_version(&conf, MBEDTLS_SSL_VERSION_TLS1_2);
    if ((r = mbedtls_ssl_setup(&ssl, &conf)) != 0) { status = -6; goto done; }
    mbedtls_ssl_set_hostname(&ssl, UPD_HOST);
    mbedtls_ssl_set_bio(&ssl, &fd, mbedtls_net_send, mbedtls_net_recv, NULL);
    while ((r = mbedtls_ssl_handshake(&ssl)) != 0)
        if (r != MBEDTLS_ERR_SSL_WANT_READ && r != MBEDTLS_ERR_SSL_WANT_WRITE) { bv_log("update check: TLS handshake -0x%04x", -r); status = -7; goto done; }
    {
        static const char req[] = "GET " UPD_PATH " HTTP/1.1\r\nHost: " UPD_HOST "\r\nUser-Agent: BrawlVita-update-check\r\n"
                                  "Accept: application/vnd.github+json\r\nConnection: close\r\n\r\n";
        int w = 0, len = (int)sizeof req - 1;
        while (w < len) {
            r = mbedtls_ssl_write(&ssl, (const unsigned char *)req + w, (size_t)(len - w));
            if (r == MBEDTLS_ERR_SSL_WANT_READ || r == MBEDTLS_ERR_SSL_WANT_WRITE) continue;
            if (r <= 0) { bv_log("update check: TLS write -0x%04x", -r); status = -8; goto done; }
            w += r;
        }
    }
    while (n < cap) {
        r = mbedtls_ssl_read(&ssl, (unsigned char *)out + n, (size_t)(cap - n));
        if (r == MBEDTLS_ERR_SSL_WANT_READ || r == MBEDTLS_ERR_SSL_WANT_WRITE) continue;
        if (r <= 0) break;   /* closed (Connection: close) or an error after some data */
        n += r;
        out[n] = 0;
        const char *t = strstr(out, "\"tag_name\"");
        if (t && strchr(t + 10, '"') && strchr(strchr(t + 10, '"') + 1, '"') && strchr(strchr(strchr(t + 10, '"') + 1, '"') + 1, '"')) break;   /* the tag is in */
    }
    out[n] = 0;
    if (!strncmp(out, "HTTP/1.", 7) && strlen(out) > 12) status = atoi(out + 9);
    mbedtls_ssl_close_notify(&ssl);
done:
    mbedtls_net_free(&fd);
    mbedtls_ssl_free(&ssl);
    mbedtls_ssl_config_free(&conf);
    mbedtls_ctr_drbg_free(&drbg);
    mbedtls_entropy_free(&ent);
    mbedtls_psa_crypto_free();
    return status;
}

static int update_thread(SceSize args, void *argp) {
    (void)args; (void)argp;
    static char net_mem[128 * 1024];
    int r, status = 0, net = 0, ctl = 0;
    char *body = NULL;
    sceKernelDelayThread(3 * 1000 * 1000);   /* after the first loading burst */
    if (sceSysmoduleLoadModule(SCE_SYSMODULE_NET) < 0) { bv_log("update check: net module not loaded"); goto out; }
    SceNetInitParam np = {net_mem, (int)sizeof net_mem, 0};
    /* run 275: sceNetShowNetstat() did not return the expected 'not initialised' code, sceNetInit was skipped and sceNetCtlInit failed
     * (0x8041211d). Now: start the library whenever netstat does not answer 0; an 'already started' failure of sceNetInit is logged and ignored. */
    int ns = sceNetShowNetstat();
    if (ns != 0) {
        r = sceNetInit(&np);
        if (r >= 0) net = 1;
        bv_log("update check: netstat 0x%08x -> sceNetInit 0x%08x", ns, r);
    }
    if ((r = sceNetCtlInit()) < 0 && r != (int)0x80412102) { bv_log("update check: sceNetCtlInit 0x%08x", r); goto out; }
    ctl = r >= 0;
    int state = 0;
    for (int i = 0; i < 10; i++) {   /* the Vita may still be joining the Wi-Fi network */
        if (sceNetCtlInetGetState(&state) >= 0 && state == SCE_NETCTL_STATE_CONNECTED) break;
        sceKernelDelayThread(1000 * 1000);
    }
    if (state != SCE_NETCTL_STATE_CONNECTED) { bv_log("update check: no Wi-Fi connection (state %d): skipped", state); goto out; }
    {
        const int cap = 12 * 1024;   /* tag_name comes in the first ~2 KB of the first release object */
        body = (char *)malloc(cap + 1);
        if (!body) goto out;
        status = https_get(body, cap);
        if (status != 200) { bv_log("update check: HTTP status %d", status); goto out; }
    }
    char tag[32];
    if (find_tag(body, tag, sizeof tag) && (tag_clean(tag), tag[0])) {
        if (strcmp(tag, g_tag) != 0) {
            int o = 1 - g_cur;
            snprintf(g_tags[o], sizeof g_tags[o], "%s", tag);
            g_seens[o] = (long)time(NULL);
            g_cur = o;
            cache_write();
        }
        bv_log("update check: newest release %s (this build %d.%d) -> %s", g_tag, UPD_THIS / 10000, UPD_THIS / 100 % 100,
               ver_value(g_tag) > UPD_THIS ? "NEW VERSION: listed in the inbox" : "up to date");
    } else {
        bv_log("update check: no tag in the reply (%d bytes)", (int)strlen(body));
    }
out:
    free(body);
    if (ctl) sceNetCtlTerm();
    if (net) sceNetTerm();
    return sceKernelExitDeleteThread(0);
}

void bv_update_start(void) {
    cache_read();
    if (g_tag[0]) bv_log("update check: cached newest release %s", g_tag);
    if (!bv_update_check) { bv_log("update check: off (update_check=0)"); return; }
    SceUID th = sceKernelCreateThread("bv_update", update_thread, 0x10000100 + 16, 256 * 1024, 0, 0, NULL);   /* run 273: +60 was refused (0x80028023, outside the user range) */
    if (th < 0) { bv_log("update check: thread 0x%08x", th); return; }
    sceKernelStartThread(th, 0, NULL);
}
