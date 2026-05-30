CC := gcc
TARGET := imsak_blindpwn

CFLAGS := -O0 -fno-omit-frame-pointer -fstack-protector-strong -no-pie
LDFLAGS := -Wl,-z,relro,-z,now,-z,noexecstack

.PHONY: all clean dist

all: $(TARGET)

$(TARGET): chall.c
	$(CC) $(CFLAGS) chall.c -o $(TARGET) $(LDFLAGS)

dist: $(TARGET)
	mkdir -p dist
	cp $(TARGET) dist/$(TARGET)
	cp /lib/x86_64-linux-gnu/libc.so.6 dist/libc.so.6
	cp /lib64/ld-linux-x86-64.so.2 dist/ld-linux-x86-64.so.2

clean:
	rm -f $(TARGET)
	rm -rf dist
