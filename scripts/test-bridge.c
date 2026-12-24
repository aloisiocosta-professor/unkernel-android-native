#include <assert.h>
#include <jni.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

JNIEXPORT jlong JNICALL Java_dev_unkernel_nativeapp_NativeBridge_probe(JNIEnv *, jobject, jbyteArray);
static const char *input;
static jsize size;
static int calls;
static jboolean pending_exception;
static jsize length(JNIEnv *e, jarray a) { (void)e; (void)a; return size; }
static void region(JNIEnv *e, jbyteArray a, jsize s, jsize n, jbyte *out) {
    (void)e; (void)a; memcpy(out, input + s, (size_t)n);
}
static jboolean exception(JNIEnv *e) { (void)e; return pending_exception; }
int64_t unkernel_probe(const char *path) {
    calls++;
    assert(strcmp(path, "/private/test") == 0);
    return 42;
}
int main(void) {
    struct JNINativeInterface_ table = {0};
    table.GetArrayLength = length;
    table.GetByteArrayRegion = region;
    table.ExceptionCheck = exception;
    JNIEnv env = &table;
    jbyteArray marker = (jbyteArray)&table;
    assert(Java_dev_unkernel_nativeapp_NativeBridge_probe(&env, NULL, NULL) == -1);
    size = 0;
    assert(Java_dev_unkernel_nativeapp_NativeBridge_probe(&env, NULL, marker) == -1);
    size = 20000;
    assert(Java_dev_unkernel_nativeapp_NativeBridge_probe(&env, NULL, marker) == -1);
    input = "bad\0path"; size = 8;
    assert(Java_dev_unkernel_nativeapp_NativeBridge_probe(&env, NULL, marker) == -1);
    input = "/private/test"; size = (jsize)strlen(input);
    pending_exception = JNI_TRUE;
    assert(Java_dev_unkernel_nativeapp_NativeBridge_probe(&env, NULL, marker) == -1);
    pending_exception = JNI_FALSE;
    assert(calls == 0);
    assert(Java_dev_unkernel_nativeapp_NativeBridge_probe(&env, NULL, marker) == 42);
    assert(calls == 1);
    puts("JNI boundary: 6 cases passed (Rust stub; no Android runtime)");
    return 0;
}
