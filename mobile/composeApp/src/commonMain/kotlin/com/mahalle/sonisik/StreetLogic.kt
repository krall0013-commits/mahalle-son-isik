package com.mahalle.sonisik

import androidx.compose.ui.geometry.Offset
import kotlin.math.hypot
import kotlin.math.min

/** Normalized street waypoints for the single-street prototype. */
object StreetGeometry {
    val cableStops: List<Offset> = listOf(
        Offset(0.30f, 0.68f),
        Offset(0.45f, 0.53f),
        Offset(0.62f, 0.61f),
    )
    val generator: Offset = Offset(0.79f, 0.39f)
    val lamp: Offset = Offset(0.88f, 0.22f)
    val spawn: Offset = Offset(0.14f, 0.82f)

    const val routeReachRadius = 0.075f
    const val generatorReachRadius = 0.12f
    const val minX = 0.06f
    const val maxX = 0.94f
    const val minY = 0.12f
    const val maxY = 0.92f
}

fun distance(a: Offset, b: Offset): Float = hypot(a.x - b.x, a.y - b.y)

fun clampToStreet(point: Offset): Offset =
    Offset(
        point.x.coerceIn(StreetGeometry.minX, StreetGeometry.maxX),
        point.y.coerceIn(StreetGeometry.minY, StreetGeometry.maxY),
    )

/**
 * Moves [from] toward [to] by at most [maxStep] in normalized coordinates.
 * Returns the new position (clamped to the playable street bounds).
 */
fun stepToward(from: Offset, to: Offset, maxStep: Float): Offset {
    val dx = to.x - from.x
    val dy = to.y - from.y
    val dist = hypot(dx, dy)
    if (dist <= 1e-6f || dist <= maxStep) return clampToStreet(to)
    val scale = maxStep / dist
    return clampToStreet(Offset(from.x + dx * scale, from.y + dy * scale))
}

/** Advances cable route index when the player is close enough to the next stop. */
fun advanceRouteProgress(player: Offset, progress: Int, stops: List<Offset> = StreetGeometry.cableStops): Int {
    if (progress >= stops.size) return progress
    return if (distance(player, stops[progress]) < StreetGeometry.routeReachRadius) {
        progress + 1
    } else {
        progress
    }
}

fun canActivateGenerator(
    player: Offset,
    routeProgress: Int,
    alreadyPowered: Boolean,
    stops: List<Offset> = StreetGeometry.cableStops,
): Boolean {
    if (alreadyPowered) return false
    if (routeProgress < stops.size) return false
    return distance(player, StreetGeometry.generator) < StreetGeometry.generatorReachRadius
}

/** Light drain per 250ms tick while the lantern is on and the street is not powered. */
fun drainLight(current: Float, amount: Float = 0.14f): Float = (current - amount).coerceAtLeast(0f)

/**
 * Step size for continuous movement toward a tap target.
 * ~0.028 per 16ms frame ≈ reach across the street in under a second without teleporting.
 */
fun movementStepForFrame(deltaMillis: Long, unitsPerSecond: Float = 0.55f): Float {
    val clamped = min(deltaMillis, 50L).coerceAtLeast(1L)
    return unitsPerSecond * (clamped / 1000f)
}
