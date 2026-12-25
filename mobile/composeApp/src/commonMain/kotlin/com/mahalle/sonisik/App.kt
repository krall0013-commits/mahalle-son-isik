package com.mahalle.sonisik

import androidx.compose.animation.core.animateOffsetAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.weight
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay
import kotlin.math.hypot

private val Night = Color(0xFF101923)
private val Street = Color(0xFF26333B)
private val Warm = Color(0xFFFFC66D)
private val Cable = Color(0xFF8CE0D0)
private val House = Color(0xFF34434A)
private val CableStops = listOf(Offset(0.30f, 0.68f), Offset(0.45f, 0.53f), Offset(0.62f, 0.61f))
private val GeneratorPoint = Offset(0.79f, 0.39f)
private val LampPoint = Offset(0.88f, 0.22f)

@Composable
fun App() {
    var player by remember { mutableStateOf(Offset(0.14f, 0.82f)) }
    val animatedPlayer by animateOffsetAsState(targetValue = player, animationSpec = tween(durationMillis = 220))
    var lanternOn by remember { mutableStateOf(false) }
    var light by remember { mutableFloatStateOf(100f) }
    var routeProgress by remember { mutableIntStateOf(0) }
    var powered by remember { mutableStateOf(false) }
    var collapsed by remember { mutableStateOf(false) }

    fun resetRun() {
        player = Offset(0.14f, 0.82f)
        lanternOn = false
        light = 100f
        routeProgress = 0
        collapsed = false
    }

    LaunchedEffect(lanternOn, powered) {
        while (lanternOn && !powered) {
            delay(250)
            light = (light - 0.14f).coerceAtLeast(0f)
            if (light <= 0f) {
                lanternOn = false
                collapsed = true
                player = Offset(0.14f, 0.82f)
                routeProgress = 0
                light = 100f
            }
        }
    }

    MaterialTheme {
        Surface(modifier = Modifier.fillMaxSize(), color = Night) {
            Column(
                modifier = Modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 14.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column {
                        Text("MAHALLE · SON IŞIK", color = Warm, style = MaterialTheme.typography.labelLarge)
                        Text("Kıyı Sokağı", color = Color.White, style = MaterialTheme.typography.headlineSmall)
                    }
                    Text("Işık: %${light.toInt()}", color = Warm, style = MaterialTheme.typography.titleMedium)
                }

                Box(modifier = Modifier.weight(1f).fillMaxWidth()) {
                    StreetScene(
                        player = animatedPlayer,
                        lanternOn = lanternOn,
                        routeProgress = routeProgress,
                        powered = powered,
                        onMove = { point ->
                            player = point
                            if (lanternOn && routeProgress < CableStops.size &&
                                distance(point, CableStops[routeProgress]) < 0.075f
                            ) routeProgress += 1
                        },
                    )
                    Column(
                        modifier = Modifier.align(Alignment.TopStart).padding(12.dp),
                        verticalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        Text(
                            when {
                                powered -> "Mahalle yeniden ışıklandı."
                                collapsed -> "Işık tükendi. Tur başa döndü."
                                routeProgress == CableStops.size -> "Kablo rotası bulundu. Jeneratöre git."
                                lanternOn -> "Eski kablo izini takip et."
                                else -> "Sokağı keşfet. Anı Feneri'ni aç."
                            },
                            color = Color.White,
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Text("Karakteri sürükle veya sokağa dokun.", color = Color(0xFFB7C5CC), style = MaterialTheme.typography.labelSmall)
                    }
                }

                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(
                        modifier = Modifier.weight(1f),
                        onClick = { lanternOn = !lanternOn && !powered },
                        enabled = !powered,
                    ) { Text(if (lanternOn) "Feneri kapat" else "Anı Feneri") }
                    Button(
                        modifier = Modifier.weight(1f),
                        onClick = {
                            if (routeProgress == CableStops.size && distance(player, GeneratorPoint) < 0.12f) {
                                powered = true
                                lanternOn = false
                            }
                        },
                        enabled = !powered && routeProgress == CableStops.size && distance(player, GeneratorPoint) < 0.12f,
                    ) { Text(if (powered) "Jeneratör açık" else "Jeneratörü çalıştır") }
                }

                if (powered) {
                    Text("Tek lamba artık kalıcı yanıyor. İlk sokak yeniden nefes alıyor.", color = Warm)
                    Button(onClick = { powered = false; resetRun() }) { Text("Turu yeniden oyna") }
                } else if (collapsed) {
                    Button(onClick = { resetRun() }) { Text("Yeniden dene") }
                } else {
                    Text(
                        "Eski kablo izi: $routeProgress / ${CableStops.size} · Fener açıkken ışık azalır.",
                        color = Color(0xFFB7C5CC),
                        style = MaterialTheme.typography.labelSmall,
                    )
                }
            }
        }
    }
}

@Composable
private fun StreetScene(
    player: Offset,
    lanternOn: Boolean,
    routeProgress: Int,
    powered: Boolean,
    onMove: (Offset) -> Unit,
) {
    Canvas(
        modifier = Modifier
            .fillMaxSize()
            .background(Night)
            .pointerInput(lanternOn, routeProgress) {
                detectTapGestures { tap ->
                    val point = Offset(tap.x / size.width, tap.y / size.height)
                    onMove(Offset(point.x.coerceIn(0.06f, 0.94f), point.y.coerceIn(0.12f, 0.92f)))
                }
            }
            .pointerInput(lanternOn, routeProgress) {
                detectDragGestures { change, _ ->
                    val point = Offset(change.position.x / size.width, change.position.y / size.height)
                    onMove(Offset(point.x.coerceIn(0.06f, 0.94f), point.y.coerceIn(0.12f, 0.92f)))
                }
            },
    ) {
        val w = size.width
        val h = size.height
        fun p(point: Offset) = Offset(point.x * w, point.y * h)

        drawRect(Night)
        drawRoundRect(House, topLeft = Offset(w * 0.03f, h * 0.18f), size = Size(w * 0.24f, h * 0.27f), cornerRadius = androidx.compose.ui.geometry.CornerRadius(18f))
        drawRoundRect(House, topLeft = Offset(w * 0.70f, h * 0.08f), size = Size(w * 0.27f, h * 0.28f), cornerRadius = androidx.compose.ui.geometry.CornerRadius(18f))
        drawRoundRect(Street, topLeft = Offset(w * 0.08f, h * 0.40f), size = Size(w * 0.84f, h * 0.48f), cornerRadius = androidx.compose.ui.geometry.CornerRadius(36f))

        if (lanternOn || powered) {
            val start = p(Offset(0.14f, 0.82f))
            val path = Path().apply {
                moveTo(start.x, start.y)
                CableStops.forEach { lineTo(p(it).x, p(it).y) }
                lineTo(p(GeneratorPoint).x, p(GeneratorPoint).y)
                lineTo(p(LampPoint).x, p(LampPoint).y)
            }
            drawPath(path, if (powered) Warm else Cable, style = Stroke(width = 5f, cap = StrokeCap.Round))
            CableStops.forEachIndexed { index, stop ->
                drawCircle(if (index < routeProgress || powered) Warm else Cable, radius = 9f, center = p(stop))
            }
        }

        drawRoundRect(Color(0xFF59656A), topLeft = p(GeneratorPoint), size = Size(w * 0.10f, h * 0.11f), cornerRadius = androidx.compose.ui.geometry.CornerRadius(10f))
        drawCircle(if (powered) Warm else Color(0xFF68757A), radius = 12f, center = p(LampPoint))
        if (powered) {
            drawCircle(Warm.copy(alpha = 0.22f), radius = w * 0.16f, center = p(LampPoint))
            drawCircle(Warm, radius = 17f, center = p(LampPoint))
        }
        if (lanternOn) drawCircle(Warm.copy(alpha = 0.10f), radius = w * 0.23f, center = p(player))
        drawCircle(Color(0xFF18242C), radius = 22f, center = p(player) + Offset(0f, 14f))
        drawCircle(Color(0xFFE8C9A0), radius = 13f, center = p(player))
        drawRoundRect(Color(0xFF6EA6A1), topLeft = p(player) + Offset(-11f, 12f), size = Size(22f, 30f), cornerRadius = androidx.compose.ui.geometry.CornerRadius(8f))
    }
}

private fun distance(a: Offset, b: Offset): Float = hypot(a.x - b.x, a.y - b.y)
