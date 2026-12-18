# Сборка hello_world (первая версия, точка входа _start)
#   make, make release  – финальная сборка: без отладочной информации, после strip
#   make debug          – отладочная сборка: ассемблирование с -g, символы не удаляются
#   make run, run-debug – запуск соответствующей версии в qemu-riscv64
#   make clean          – удалить объектные и исполняемые файлы
CROSS  ?= riscv64-linux-gnu-
AS      = $(CROSS)as
LD      = $(CROSS)ld
STRIP   = $(CROSS)strip
QEMU   ?= qemu-riscv64

PROG    = hello_world
SRC     = $(PROG).S
REL     = $(PROG)
DBG     = $(PROG)_debug

.PHONY: all release debug run run-debug clean

all: release

release: $(REL)
debug:   $(DBG)

# финальная версия
$(REL).o: $(SRC)
	$(AS) $< -o $@
$(REL): $(REL).o
	$(LD) -o $@ $<
	$(STRIP) $@

# отладочная версия: -g записывает в объектный файл секции .debug_*
$(DBG).o: $(SRC)
	$(AS) -g $< -o $@
$(DBG): $(DBG).o
	$(LD) -o $@ $<

run: $(REL)
	$(QEMU) ./$(REL)
run-debug: $(DBG)
	$(QEMU) ./$(DBG)

clean:
	rm -f *.o $(REL) $(DBG)
