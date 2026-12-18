#!/bin/bash
# Сборка hello_world кросс-инструментами RISC-V (по образцу листинга 8.5)
riscv64-linux-gnu-as -o hello_world.o hello_world.S
riscv64-linux-gnu-ld -o hello_world hello_world.o
