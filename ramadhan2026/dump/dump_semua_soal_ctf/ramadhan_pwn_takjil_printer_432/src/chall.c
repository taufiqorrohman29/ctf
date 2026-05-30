#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void setup_io(void) {
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);
    alarm(60);
}

void win(void) {
    char buf[128] = {0};
    int fd = open("flag.txt", O_RDONLY);
    if (fd < 0) {
        fd = open("/home/ctf/flag.txt", O_RDONLY);
    }
    if (fd < 0) {
        puts("flag not found");
        _exit(1);
    }

    ssize_t n = read(fd, buf, sizeof(buf) - 1);
    if (n > 0) {
        write(STDOUT_FILENO, buf, (size_t)n);
    }
    close(fd);
    _exit(0);
}

static void vuln(void) {
    char name[512];
    char msg[600];

    puts("nama lu siapa?");
    if (!fgets(name, sizeof(name), stdin)) {
        return;
    }

    puts("catat nama dulu ya:");
    printf(name, (void *)win);

    puts("\ncurhat terakhir:");
    if (!fgets(msg, sizeof(msg), stdin)) {
        return;
    }
    printf(msg);

    dprintf(STDOUT_FILENO, "\nbye\n");
}

int main(void) {
    setup_io();
    vuln();
    return 0;
}
