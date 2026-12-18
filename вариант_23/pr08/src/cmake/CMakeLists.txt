cmake_minimum_required(VERSION 3.16)
# Кросс-сборка для RISC-V: целевая система и компилятор задаются до project()
set(CMAKE_SYSTEM_NAME Linux)
set(CMAKE_SYSTEM_PROCESSOR riscv64)
set(CMAKE_ASM_COMPILER riscv64-linux-gnu-gcc)
project(hello_world ASM)
# Исполняемый файл из одного исходника на ассемблере
add_executable(hello_world hello_world.S)
# Своя точка входа _start: стартовые файлы crt*.o и libc не подключаются
target_link_options(hello_world PRIVATE -nostartfiles -nostdlib -static)
# Debug – с отладочной информацией (-g), Release – без неё и со strip (-s)
set(CMAKE_ASM_FLAGS_DEBUG "-g")
set(CMAKE_ASM_FLAGS_RELEASE "")
set(CMAKE_EXE_LINKER_FLAGS_RELEASE "-s")
