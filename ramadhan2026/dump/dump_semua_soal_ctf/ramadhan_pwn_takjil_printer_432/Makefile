CC := gcc
CFLAGS := -O2 -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=0 -fstack-protector-strong -fPIE -pie
LDFLAGS := -Wl,-z,relro -Wl,-z,lazy

all: chall

chall: src/chall.c
	$(CC) src/chall.c -o chall $(CFLAGS) $(LDFLAGS)

dist: chall
	cp chall dist/chall

clean:
	rm -f chall dist/chall

.PHONY: all dist clean
