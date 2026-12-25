package com.mahalle.sonisik

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.drag
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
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
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameMillis
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.positionChange
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay

private val Night = Color(0xFF101923)
private val Street = Color(0xFF26333B)
private val Warm = Color(0xFFFFC66D)
private val Cable = Color(0xFF8CE0D0)
private val House = Color(0xFF34434A)

@Composable
fun App() {
    var player by remember { mutableStateOf(StreetGeometry.spawn) }
    var moveTarget by remember { mutableStateOf(StreetGeometry.spawn) }
    var dragging by remember { mutableStateOf(false) }
    var lanternOn by remember { mutableStateOf(false) }
    var light by remember { mutableFloatStateOf(100f) }
    var routeProgress by remember { mutableIntStateOf(0) }
    var powered by remember { mutableStateOf(false) }
    var collapsed by remember { mutableStateOf(false) }

    fun applyPlayer(point: Offset) {
        val clamped = clampToStreet(point)
        player = clamped
        if (lanternOn && !powered) {
            routeProgress = advanceRouteProgress(clamped, routeProgress)
        }
    }

    fun resetRun() {
        player = StreetGeometry.spawn
        moveTarget = StreetGeometry.spawn
        dragging = false
        lanternOn = false
        light = 100f
        routeProgress = 0
        collapsed = false
    }

    // Continuous walk toward the last tap target (not a teleport).
    LaunchedEffect(moveTarget, dragging, powered) {
        if (dragging || powered) return@LaunchedEffect
        var lastFrame = 0L
        while (distance(player, moveTarget) > 0.002f) {
            withFrameMillis { frameTime ->
                val delta = if (lastFrame == 0L) 16L else (frameTime - lastFrame).coerceAtLeast(1L)
                lastFrame = frameTime
                val step = movementStepForFrame(delta)
                applyPlayer(stepToward(player, moveTarget, step))
            }
        }
    }

    LaunchedEffect(lanternOn, powered) {
        while (lanternOn && !powered) {
            delay(250)
            light = drainLight(light)
            if (light <= 0f) {
                lanternOn = false
                collapsed = true
                player = StreetGeometry.spawn
                moveTarget = StreetGeometry.spawn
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
                        player = player,
                        lanternOn = lanternOn,
                        routeProgress = routeProgress,
                        powered = powered,
                        onTap = { point ->
                            if (!powered) {
                                dragging = false
                                moveTarget = clampToStreet(point)
                            }
                        },
                        onDragStart = { point ->
                            if (!powered) {
                                dragging = true
                                moveTarget = clampToStreet(point)
                                applyPlayer(point)
                            }
                        },
                        onDrag = { point ->
                            if (!powered) {
                                dragging = true
                                moveTarget = clampToStreet(point)
                                applyPlayer(point)
                            }
                        },
                        onDragEnd = {
                            dragging = false
                            moveTarget = player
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
                                routeProgress == StreetGeometry.cableStops.size -> "Kablo rotası bulundu. Jeneratöre git."
                                lanternOn -> "Eski kablo izini takip et."
                                else -> "Sokağı keşfet. Anı Feneri'ni aç."
                            },
                            color = Color.White,
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        Text(
                            "Dokun: yürü · Sürükle: kontrollü hareket",
                            color = Color(0xFFB7C5CC),
                            style = MaterialTheme.typography.labelSmall,
                        )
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
                            if (canActivateGenerator(player, routeProgress, powered)) {
                                powered = true
                                lanternOn = false
                            }
                        },
                        enabled = canActivateGenerator(player, routeProgress, powered),
                    ) { Text(if (powered) "Jeneratör açık" else "Jeneratörü çalıştır") }
                }

                if (powered) {
                    Text("Tek lamba artık kalıcı yanıyor. İlk sokak yeniden nefes alıyor.", color = Warm)
                    Button(onClick = { powered = false; resetRun() }) { Text("Turu yeniden oyna") }
                } else if (collapsed) {
                    Button(onClick = { resetRun() }) { Text("Yeniden dene") }
                } else {
                    Text(
                        "Eski kablo izi: $routeProgress / ${StreetGeometry.cableStops.size} · Fener açıkken ışık azalır.",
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
    onTap: (Offset) -> Unit,
    onDragStart: (Offset) -> Unit,
    onDrag: (Offset) -> Unit,
    onDragEnd: () -> Unit,
) {
    val latestOnTap by rememberUpdatedState(onTap)
    val latestOnDragStart by rememberUpdatedState(onDragStart)
    val latestOnDrag by rememberUpdatedState(onDrag)
    val latestOnDragEnd by rememberUpdatedState(onDragEnd)

    Canvas(
        modifier = Modifier
            .fillMaxSize()
            .background(Night)
            // Keys intentionally stable: lantern/route changes must not cancel an active drag.
            .pointerInput(Unit) {
                awaitEachGesture {
                    val down = awaitFirstDown(requireUnconsumed = false)
                    val origin = Offset(
                        down.position.x / size.width,
                        down.position.y / size.height,
                    )
                    var dragged = false
                    val dragResult = drag(down.id) { change ->
                        if (change.positionChange() != Offset.Zero) {
                            change.consume()
                            val point = Offset(
                                change.position.x / size.width,
                                change.position.y / size.height,
                            )
                            if (!dragged) {
                                dragged = true
                                latestOnDragStart(point)
                            } else {
                                latestOnDrag(point)
                            }
                        }
                    }
                    if (!dragged) {
                        latestOnTap(origin)
                    } else {
                        latestOnDragEnd()
                    }
                    // drag() returns false if the pointer was cancelled; still end cleanly.
                    if (dragged && !dragResult) {
                        latestOnDragEnd()
                    }
                }
            },
    ) {
        val w = size.width
        val h = size.height
        fun p(point: Offset) = Offset(point.x * w, point.y * h)

        drawRect(Night)
        drawRoundRect(
            House,
            topLeft = Offset(w * 0.03f, h * 0.18f),
            size = Size(w * 0.24f, h * 0.27f),
            cornerRadius = CornerRadius(18f),
        )
        drawRoundRect(
            House,
            topLeft = Offset(w * 0.70f, h * 0.08f),
            size = Size(w * 0.27f, h * 0.28f),
            cornerRadius = CornerRadius(18f),
        )
        drawRoundRect(
            Street,
            topLeft = Offset(w * 0.08f, h * 0.40f),
            size = Size(w * 0.84f, h * 0.48f),
            cornerRadius = CornerRadius(36f),
        )

        if (lanternOn || powered) {
            val start = p(StreetGeometry.spawn)
            val path = Path().apply {
                moveTo(start.x, start.y)
                StreetGeometry.cableStops.forEach { lineTo(p(it).x, p(it).y) }
                lineTo(p(StreetGeometry.generator).x, p(StreetGeometry.generator).y)
                lineTo(p(StreetGeometry.lamp).x, p(StreetGeometry.lamp).y)
            }
            drawPath(path, if (powered) Warm else Cable, style = Stroke(width = 5f, cap = StrokeCap.Round))
            StreetGeometry.cableStops.forEachIndexed { index, stop ->
                drawCircle(
                    if (index < routeProgress || powered) Warm else Cable,
                    radius = 9f,
                    center = p(stop),
                )
            }
        }

        drawRoundRect(
            Color(0xFF59656A),
            topLeft = p(StreetGeometry.generator),
            size = Size(w * 0.10f, h * 0.11f),
            cornerRadius = CornerRadius(10f),
        )
        drawCircle(if (powered) Warm else Color(0xFF68757A), radius = 12f, center = p(StreetGeometry.lamp))
        if (powered) {
            drawCircle(Warm.copy(alpha = 0.22f), radius = w * 0.16f, center = p(StreetGeometry.lamp))
            drawCircle(Warm, radius = 17f, center = p(StreetGeometry.lamp))
        }
        if (lanternOn) drawCircle(Warm.copy(alpha = 0.10f), radius = w * 0.23f, center = p(player))
        drawCircle(Color(0xFF18242C), radius = 22f, center = p(player) + Offset(0f, 14f))
        drawCircle(Color(0xFFE8C9A0), radius = 13f, center = p(player))
        drawRoundRect(
            Color(0xFF6EA6A1),
            topLeft = p(player) + Offset(-11f, 12f),
            size = Size(22f, 30f),
            cornerRadius = CornerRadius(8f),
        )
    }
}
