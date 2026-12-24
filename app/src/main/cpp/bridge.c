#include <jni.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

extern int64_t unkernel_probe(const char *directory);

JNIEXPORT jlong JNICALL
Java_dev_unkernel_nativeapp_NativeBridge_probe(JNIEnv *env, jobject self, jbyteArray path) {
    (void)self;
    if (!path) return -1;
    jsize length = (*env)->GetArrayLength(env, path);
    if (length <= 0 || length > 16384) return -1;
    char *buffer = malloc((size_t)length + 1);
    if (!buffer) return -2;
    (*env)->GetByteArrayRegion(env, path, 0, length, (jbyte *)buffer);
    if ((*env)->ExceptionCheck(env)) { free(buffer); return -1; }
    if (memchr(buffer, 0, (size_t)length)) { free(buffer); return -1; }
    buffer[length] = 0;
    int64_t result = unkernel_probe(buffer);
    free(buffer);
    return (jlong)result;
}
