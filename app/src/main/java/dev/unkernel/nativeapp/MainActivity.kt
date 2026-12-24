package dev.unkernel.nativeapp

import android.app.Activity
import android.os.Bundle
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import java.util.concurrent.Executors

class MainActivity : Activity() {
    private val worker = Executors.newSingleThreadExecutor()
    private var closed = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val panel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            val padding = (24 * resources.displayMetrics.density).toInt()
            setPadding(padding, padding, padding, padding)
        }
        val title = TextView(this).apply {
            text = "Unkernel Native — protótipo"
            textSize = 23f
        }
        val status = TextView(this).apply {
            text = "Base Android + Rust ARM64.\nLinux ainda não integrado.\n\n" +
                "O diagnóstico grava um contador real no armazenamento privado do app. " +
                "Feche, reabra e execute novamente para verificar a continuidade."
            textSize = 17f
            setTextIsSelectable(true)
        }
        val button = Button(this).apply { text = "Testar Rust e persistência" }
        button.setOnClickListener {
            button.isEnabled = false
            status.text = "Executando diagnóstico…"
            val path = filesDir.absolutePath.toByteArray(Charsets.UTF_8)
            worker.execute {
                val message = try {
                    when (val result = NativeBridge.probe(path)) {
                        -1L -> "Erro: caminho inválido."
                        -2L -> "Erro de armazenamento. O contador pode já ter sido gravado; tente novamente."
                        -3L -> "Contador inválido; arquivo preservado para inspeção."
                        -4L -> "Falha interna no núcleo Rust."
                        else -> if (result > 0) "Rust respondeu. Contador persistido: $result.\n" +
                            "Isso valida a integração nativa; o Linux ainda não inicializa."
                            else "Resultado inesperado: $result"
                    }
                } catch (e: LinkageError) {
                    "Não foi possível carregar as bibliotecas ARM64: ${e.javaClass.simpleName}"
                }
                runOnUiThread {
                    if (!closed) { status.text = message; button.isEnabled = true }
                }
            }
        }
        panel.addView(title)
        panel.addView(status)
        panel.addView(button)
        setContentView(panel)
    }

    override fun onDestroy() {
        closed = true
        worker.shutdown()
        super.onDestroy()
    }
}
