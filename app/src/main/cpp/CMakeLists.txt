cmake_minimum_required(VERSION 3.22.1)
project(unkernel_jni C)
add_library(unkernel_core SHARED IMPORTED)
set_target_properties(unkernel_core PROPERTIES IMPORTED_LOCATION
    "${CMAKE_CURRENT_LIST_DIR}/../../../../native/target/aarch64-linux-android/release/libunkernel_core.so")
add_library(unkernel_jni SHARED bridge.c)
target_compile_options(unkernel_jni PRIVATE -Wall -Wextra -Werror)
target_link_options(unkernel_jni PRIVATE "-Wl,-z,max-page-size=16384")
target_link_libraries(unkernel_jni PRIVATE unkernel_core)
