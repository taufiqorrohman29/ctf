#define _GNU_SOURCE

#include <arpa/inet.h>
#include <errno.h>
#include <linux/audit.h>
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <netinet/in.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/syscall.h>
#include <sys/types.h>
#include <unistd.h>

#ifndef DEFAULT_PORT
#define DEFAULT_PORT 214
#endif

#define DIE(msg)            \
    do {                    \
        perror(msg);        \
        _exit(EXIT_FAILURE); \
    } while (0)

#define SC_ALLOW(syscall_nr)                                             \
    BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, (syscall_nr), 0, 1),            \
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW)

__attribute__((naked, used)) void gadget_pop_rdi(void) {
    __asm__("pop %rdi; ret;");
}

__attribute__((naked, used)) void gadget_pop_rsi(void) {
    __asm__("pop %rsi; ret;");
}

__attribute__((naked, used)) void gadget_pop_rdx(void) {
    __asm__("pop %rdx; ret;");
}

static int install_seccomp(void) {
    struct sock_filter filter[] = {
        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, arch)),
        BPF_JUMP(BPF_JMP | BPF_JEQ | BPF_K, AUDIT_ARCH_X86_64, 1, 0),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_KILL_PROCESS),

        BPF_STMT(BPF_LD | BPF_W | BPF_ABS, offsetof(struct seccomp_data, nr)),
        SC_ALLOW(__NR_read),
        SC_ALLOW(__NR_write),
        SC_ALLOW(__NR_openat),
        SC_ALLOW(__NR_exit),
        SC_ALLOW(__NR_exit_group),
        SC_ALLOW(__NR_rt_sigreturn),
        BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_KILL_PROCESS),
    };

    struct sock_fprog prog = {
        .len = (unsigned short)(sizeof(filter) / sizeof(filter[0])),
        .filter = filter,
    };

    if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) == -1) {
        return -1;
    }
    if (prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &prog) == -1) {
        return -1;
    }
    return 0;
}

__attribute__((noinline)) void imsak(void) {
    char buf[0x80];
    ssize_t nread = read(STDIN_FILENO, buf, 0x300);
    if (nread <= 0) {
        _exit(0);
    }
}

static void handle_client(int cfd) {
    if (dup2(cfd, STDIN_FILENO) < 0 || dup2(cfd, STDOUT_FILENO) < 0 || dup2(cfd, STDERR_FILENO) < 0) {
        _exit(1);
    }
    close(cfd);

    alarm(2);
    if (install_seccomp() != 0) {
        _exit(1);
    }

    imsak();
    write(STDOUT_FILENO, "OK\n", 3);
}

static int start_server(uint16_t port) {
    int lfd = socket(AF_INET, SOCK_STREAM, 0);
    if (lfd < 0) {
        DIE("socket");
    }

    int one = 1;
    if (setsockopt(lfd, SOL_SOCKET, SO_REUSEADDR, &one, sizeof(one)) < 0) {
        DIE("setsockopt");
    }

    struct sockaddr_in addr;
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = htonl(INADDR_ANY);
    addr.sin_port = htons(port);

    if (bind(lfd, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        DIE("bind");
    }
    if (listen(lfd, 128) < 0) {
        DIE("listen");
    }
    return lfd;
}

int main(int argc, char **argv) {
    uint16_t port = DEFAULT_PORT;
    if (argc > 1) {
        char *end = NULL;
        long p = strtol(argv[1], &end, 10);
        if (end == argv[1] || *end != '\0' || p <= 0 || p > 65535) {
            fprintf(stderr, "Usage: %s [port]\n", argv[0]);
            return 1;
        }
        port = (uint16_t)p;
    }

    signal(SIGCHLD, SIG_IGN);
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);

    int lfd = start_server(port);
    for (;;) {
        int cfd = accept(lfd, NULL, NULL);
        if (cfd < 0) {
            if (errno == EINTR) {
                continue;
            }
            DIE("accept");
        }

        pid_t pid = fork();
        if (pid < 0) {
            close(cfd);
            continue;
        }
        if (pid == 0) {
            close(lfd);
            handle_client(cfd);
            _exit(0);
        }
        close(cfd);
    }
}
