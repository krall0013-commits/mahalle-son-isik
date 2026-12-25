package com.mahalle.sonisik

import androidx.compose.ui.geometry.Offset
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class StreetLogicTest {
    @Test
    fun stepToward_doesNotTeleportAcrossStreet() {
        val from = StreetGeometry.spawn
        val to = StreetGeometry.lamp
        val mid = stepToward(from, to, maxStep = 0.05f)
        assertTrue(distance(from, mid) <= 0.051f)
        assertTrue(distance(from, mid) > 0.01f)
        assertTrue(distance(mid, to) < distance(from, to))
    }

    @Test
    fun clampToStreet_keepsPointInsidePlayableBounds() {
        val clamped = clampToStreet(Offset(-1f, 2f))
        assertEquals(StreetGeometry.minX, clamped.x)
        assertEquals(StreetGeometry.maxY, clamped.y)
    }

    @Test
    fun advanceRouteProgress_requiresProximity() {
        val far = StreetGeometry.spawn
        assertEquals(0, advanceRouteProgress(far, 0))
        val near = StreetGeometry.cableStops[0]
        assertEquals(1, advanceRouteProgress(near, 0))
    }

    @Test
    fun canActivateGenerator_needsFullRouteAndProximity() {
        assertFalse(canActivateGenerator(StreetGeometry.generator, routeProgress = 2, alreadyPowered = false))
        assertFalse(canActivateGenerator(StreetGeometry.spawn, routeProgress = 3, alreadyPowered = false))
        assertTrue(canActivateGenerator(StreetGeometry.generator, routeProgress = 3, alreadyPowered = false))
        assertFalse(canActivateGenerator(StreetGeometry.generator, routeProgress = 3, alreadyPowered = true))
    }

    @Test
    fun drainLight_reachesZeroAndStops() {
        var light = 0.10f
        light = drainLight(light, amount = 0.14f)
        assertEquals(0f, light)
        light = drainLight(light, amount = 0.14f)
        assertEquals(0f, light)
    }

    @Test
    fun movementStepForFrame_scalesWithDelta() {
        val shortStep = movementStepForFrame(16L)
        val longerStep = movementStepForFrame(32L)
        assertTrue(longerStep > shortStep)
        assertTrue(shortStep > 0f)
    }
}
