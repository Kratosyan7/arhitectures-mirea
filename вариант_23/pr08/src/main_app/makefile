# Сборка main_app (вторая версия, точка входа main_app, бесконечный цикл)
#   make, make release  – финальная сборка: без отладочной информации, после strip
#   make debug          – отладочная сборка: ассемблирование с -g, символы не удаляются
#   make run, run-debug – запуск соответствующей версии в qemu-riscv64
#   make run-head N=5   – запуск с выводом только первых N строк
#   make gdbserver      – запуск отладочной версии под gdb-сервером QEMU
#   make clean          – удалить объектные и исполняемые файлы
CROSS  ?= riscv64-linux-gnu-
AS      = $(CROSS)as
LD      = $(CROSS)ld
STRIP   = $(CROSS)strip
QEMU   ?= qemu-riscv64
GDBPORT ?= 2323
N      ?= 5

PROG    = main_app
SRC     = $(PROG).S
REL     = $(PROG)
DBG     = $(PROG)_debug
ENTRY   = -e main_app

.PHONY: all release debug run run-debug run-head gdbserver clean

all: release

release: $(REL)
debug:   $(DBG)

# финальная версия
$(REL).o: $(SRC)
	$(AS) $< -o $@
$(REL): $(REL).o
	$(LD) $(ENTRY) -o $@ $<
	$(STRIP) $@

# отладочная версия: -g записывает в объектный файл секции .debug_*
$(DBG).o: $(SRC)
	$(AS) -g $< -o $@
$(DBG): $(DBG).o
	$(LD) $(ENTRY) -o $@ $<

run: $(REL)
	$(QEMU) ./$(REL)
run-debug: $(DBG)
	$(QEMU) ./$(DBG)

# программа не завершается сама, поэтому вывод обрезается до N строк
run-head: $(REL)
	timeout 2 $(QEMU) ./$(REL) | head -n $(N)

# отладка: qemu ждёт подключения gdb (target remote :$(GDBPORT))
gdbserver: $(DBG)
	$(QEMU) -g $(GDBPORT) ./$(DBG)

clean:
	rm -f *.o $(REL) $(DBG)
