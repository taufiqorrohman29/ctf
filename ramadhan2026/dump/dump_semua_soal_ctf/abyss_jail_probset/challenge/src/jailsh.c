#define _GNU_SOURCE
#include <ctype.h>
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

#define FLAG_REAL_PATH "/tmp/.flag_ephemeral"
#define INPUT_SZ 512

static volatile sig_atomic_t g_running = 1;

static const uint8_t FLAG_ENC[] = {
    0x08, 0x1b, 0x17, 0x1b, 0x1e, 0x12, 0x1b, 0x14, 0x19, 0x0e,
    0x1c, 0x21, 0x38, 0x6b, 0x34, 0x29, 0x32, 0x05, 0x31, 0x69,
    0x30, 0x3f, 0x38, 0x6e, 0x31, 0x05, 0x3d, 0x28, 0x69, 0x2a,
    0x05, 0x34, 0x3b, 0x34, 0x3d, 0x6b, 0x29, 0x05, 0x29, 0x3f,
    0x3e, 0x05, 0x34, 0x23, 0x3f, 0x34, 0x3d, 0x33, 0x28, 0x27,
};

static void cleanup_flag(void) {
    unlink(FLAG_REAL_PATH);
}

static void stop_running(int sig) {
    (void)sig;
    g_running = 0;
}

static void decode_flag(char *out, size_t out_sz) {
    size_t i;
    if (out_sz < sizeof(FLAG_ENC) + 1) {
        _exit(1);
    }

    for (i = 0; i < sizeof(FLAG_ENC); i++) {
        out[i] = (char)(FLAG_ENC[i] ^ 0x5a);
    }
    out[sizeof(FLAG_ENC)] = '\0';
}

static int materialize_flag(void) {
    char flag[sizeof(FLAG_ENC) + 1];
    int fd;

    decode_flag(flag, sizeof(flag));

    /* Remove stale file from previous failed sessions before creating a new one. */
    unlink(FLAG_REAL_PATH);

    fd = open(FLAG_REAL_PATH, O_CREAT | O_EXCL | O_WRONLY, 0600);
    if (fd < 0) {
        return -1;
    }

    if (write(fd, flag, strlen(flag)) < 0) {
        close(fd);
        return -1;
    }
    if (write(fd, "\n", 1) < 0) {
        close(fd);
        return -1;
    }

    if (fchmod(fd, 0400) < 0) {
        close(fd);
        return -1;
    }

    close(fd);
    return 0;
}

static void normalize_lower(const char *in, char *out, size_t out_sz) {
    size_t i;
    if (out_sz == 0) {
        return;
    }

    for (i = 0; i + 1 < out_sz && in[i] != '\0'; i++) {
        out[i] = (char)tolower((unsigned char)in[i]);
    }
    out[i] = '\0';
}

static void trim_newline(char *s) {
    size_t n = strlen(s);
    if (n > 0 && s[n - 1] == '\n') {
        s[n - 1] = '\0';
    }
}

static void first_token(const char *line, char *token, size_t token_sz) {
    size_t i = 0;

    while (*line && isspace((unsigned char)*line)) {
        line++;
    }

    while (line[i] && !isspace((unsigned char)line[i]) && i + 1 < token_sz) {
        token[i] = line[i];
        i++;
    }
    token[i] = '\0';
}

static int is_allowed_command(const char *line) {
    static const char *allowed[] = {
        "echo", "printf", "id", "whoami", "ls", "pwd", "uname", NULL,
    };

    char token[64];
    char token_lc[64];
    int i;

    first_token(line, token, sizeof(token));
    if (token[0] == '\0') {
        return 0;
    }

    normalize_lower(token, token_lc, sizeof(token_lc));
    for (i = 0; allowed[i] != NULL; i++) {
        if (strcmp(token_lc, allowed[i]) == 0) {
            return 1;
        }
    }
    return 0;
}

static int has_blocked_pattern(const char *line) {
    static const char *blocked[] = {
        "flag", "cat", "grep", "awk", "sed", "head", "tail",
        "less", "more", "strings", "xxd", "hexdump", "od ",
        "python", "perl", "ruby", "lua", "sh ", "/bin/", NULL,
    };

    char lc[INPUT_SZ];
    int i;

    normalize_lower(line, lc, sizeof(lc));

    for (i = 0; blocked[i] != NULL; i++) {
        if (strstr(lc, blocked[i]) != NULL) {
            return 1;
        }
    }

    return 0;
}

static int execute_line(const char *line) {
    pid_t pid = fork();
    int status = 0;

    if (pid < 0) {
        return -1;
    }

    if (pid == 0) {
        execl("/bin/bash", "bash", "-c", line, (char *)NULL);
        _exit(127);
    }

    if (waitpid(pid, &status, 0) < 0) {
        return -1;
    }

    return status;
}

static void print_help(void) {
    puts("allowed cmds: echo, printf, id, whoami, ls, pwd, uname, help, exit");
    puts("note: direct flag access patterns are blocked by naive filter.");
}

int main(void) {
    char line[INPUT_SZ];

    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);

    if (!isatty(STDIN_FILENO) || !isatty(STDOUT_FILENO)) {
        puts("[jail] interactive TTY required.");
        return 1;
    }

    signal(SIGINT, stop_running);
    signal(SIGTERM, stop_running);

    if (materialize_flag() != 0) {
        puts("[jail] failed to initialize runtime flag.");
        return 1;
    }
    atexit(cleanup_flag);

    puts("[jail] interactive shell mode enabled.");
    puts("[jail] try 'help'.");

    while (g_running) {
        printf("jail$ ");
        if (!fgets(line, sizeof(line), stdin)) {
            break;
        }

        trim_newline(line);

        if (line[0] == '\0') {
            continue;
        }
        if (strcmp(line, "exit") == 0) {
            break;
        }
        if (strcmp(line, "help") == 0) {
            print_help();
            continue;
        }

        if (!is_allowed_command(line)) {
            puts("blocked: command is not in allowlist.");
            continue;
        }

        if (has_blocked_pattern(line)) {
            puts("blocked: forbidden token detected.");
            continue;
        }

        if (execute_line(line) < 0) {
            puts("exec error.");
        }
    }

    puts("[jail] session closed.");
    return 0;
}
