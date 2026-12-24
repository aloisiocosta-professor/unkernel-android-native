package dev.unkernel.nativeapp

object NativeBridge {
    init { System.loadLibrary("unkernel_jni") }
    external fun probe(directoryUtf8: ByteArray): Long
}
