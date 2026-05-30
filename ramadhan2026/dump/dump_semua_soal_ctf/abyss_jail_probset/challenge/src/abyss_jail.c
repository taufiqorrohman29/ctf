#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <unistd.h>

#define MAX_NOTES 8
#define NOTE_DATA_SZ 0x40
#define EDIT_READ_SZ 0x80
#define NICK_SZ 0x100

typedef struct {
    char data[NOTE_DATA_SZ];
    void (*printer)(const char *);
    uint64_t magic;
} note_t;

static note_t *g_notes[MAX_NOTES];
static uint8_t g_alive[MAX_NOTES];
static const uint64_t NOTE_MAGIC = 0x1337c0defeedbabeULL;

static void die(const char *msg) {
    puts(msg);
    _exit(1);
}

static void init_runtime(void) {
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);

    alarm(120);
    signal(SIGPIPE, SIG_IGN);
}

static long read_long(void) {
    char buf[0x40];
    if (!fgets(buf, sizeof(buf), stdin)) {
        die("input error");
    }
    return strtol(buf, NULL, 10);
}

static void banner(void) {
    puts("========================================");
    puts("   Abyss Jail v1.0 - Notes As A Service");
    puts("========================================");
    puts("Rules:");
    puts("- You only get one session.");
    puts("- Time is limited.");
    puts("- No refunds if you corrupt your notes.");
    puts("");
}

static void safe_printer(const char *s) {
    puts(s);
}

__attribute__((noinline))
void win(const char *unused) {
    const char *shell_path = "/home/ctf/jailsh";
    char *const argv_default[] = {"/home/ctf/jailsh", NULL};
    char *const argv_local[] = {"./jailsh", NULL};
    char *const envp[] = {
        "PATH=/usr/bin:/bin",
        "TERM=xterm",
        NULL,
    };

    (void)unused;

    if (!isatty(STDIN_FILENO) || !isatty(STDOUT_FILENO)) {
        puts("[win] interactive terminal required.");
        _exit(1);
    }

    puts("[win] shell gate opened.");
    if (access(shell_path, X_OK) == 0) {
        execve(shell_path, argv_default, envp);
    } else {
        execve("./jailsh", argv_local, envp);
    }
    perror("execve");
    _exit(1);
}

static int get_index(void) {
    puts("index:");
    long idx = read_long();
    if (idx < 0 || idx >= MAX_NOTES) {
        puts("invalid index.");
        return -1;
    }
    return (int)idx;
}

static void menu_new(void) {
    int idx = get_index();
    if (idx < 0) {
        return;
    }

    if (g_notes[idx] != NULL) {
        puts("slot is already occupied.");
        return;
    }

    note_t *n = (note_t *)malloc(sizeof(note_t));
    if (!n) {
        die("malloc failed");
    }

    memset(n, 0, sizeof(*n));
    n->printer = safe_printer;
    n->magic = NOTE_MAGIC;

    puts("content:");
    ssize_t r = read(STDIN_FILENO, n->data, NOTE_DATA_SZ - 1);
    if (r <= 0) {
        die("read failed");
    }
    if (r < NOTE_DATA_SZ) {
        n->data[r] = '\0';
    } else {
        n->data[NOTE_DATA_SZ - 1] = '\0';
    }

    g_notes[idx] = n;
    g_alive[idx] = 1;
    puts("created.");
}

static void menu_edit(void) {
    int idx = get_index();
    size_t read_sz = NOTE_DATA_SZ - 1;
    if (idx < 0) {
        return;
    }
    if (!g_notes[idx]) {
        puts("empty slot.");
        return;
    }

    if (!g_alive[idx]) {
        puts("warning: stale pointer detected, edit proceeds anyway.");
        read_sz = EDIT_READ_SZ;
    }

    puts("new content:");
    ssize_t r = read(STDIN_FILENO, g_notes[idx]->data, read_sz);
    if (r <= 0) {
        die("read failed");
    }
    puts("updated.");
}

static void menu_delete(void) {
    int idx = get_index();
    if (idx < 0) {
        return;
    }
    if (!g_notes[idx]) {
        puts("empty slot.");
        return;
    }
    if (!g_alive[idx]) {
        puts("already freed.");
        return;
    }

    free(g_notes[idx]);
    g_alive[idx] = 0;

    /* intentional bug: keep dangling pointer in g_notes[idx] */
    puts("freed.");
}

static void menu_show(void) {
    int idx = get_index();
    if (idx < 0) {
        return;
    }
    if (!g_notes[idx]) {
        puts("empty slot.");
        return;
    }

    if (g_notes[idx]->magic != NOTE_MAGIC) {
        puts("integrity check failed.");
        return;
    }

    g_notes[idx]->printer(g_notes[idx]->data);
}

static void menu_hint(void) {
    puts("debug notes:");
    puts("- stale pointers are still pointers.");
    puts("- printers are just function pointers.");
    puts("- integrity must remain valid.");
}

static void run_menu(void) {
    while (1) {
        puts("");
        puts("1. new");
        puts("2. edit");
        puts("3. delete");
        puts("4. show");
        puts("5. debug hint");
        puts("6. quit");
        puts("> ");

        long choice = read_long();
        switch (choice) {
        case 1:
            menu_new();
            break;
        case 2:
            menu_edit();
            break;
        case 3:
            menu_delete();
            break;
        case 4:
            menu_show();
            break;
        case 5:
            menu_hint();
            break;
        case 6:
            puts("bye.");
            return;
        default:
            puts("invalid choice.");
            break;
        }
    }
}

int main(void) {
    char nick[NICK_SZ];

    init_runtime();
    banner();

    puts("nickname:");
    if (!fgets(nick, sizeof(nick), stdin)) {
        die("input closed");
    }

    puts("hello,");
    /* intentional format-string vulnerability */
    printf(nick);
    puts("");

    run_menu();
    return 0;
}
