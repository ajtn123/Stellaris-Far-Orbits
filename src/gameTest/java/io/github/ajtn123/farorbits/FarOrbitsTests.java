// SPDX-License-Identifier: LGPL-3.0-only
package io.github.ajtn123.farorbits;

import com.mojang.logging.LogUtils;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.MinecraftServer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.registries.RegisterEvent;
import org.slf4j.Logger;

import java.util.ArrayList;
import java.util.List;

/**
 * The GameTest server only creates its preset's dimensions, so the GameTest checks the data and samples each surface's
 * terrain noise. Running the dev server with -Dstellaris_far_orbits.verify=true generates every destination for real, logs the
 * result and stops the server.
 */
@EventBusSubscriber(modid = FarOrbits.MOD_ID)
public final class FarOrbitsTests {

    private static final Logger LOGGER = LogUtils.getLogger();

    private FarOrbitsTests() {}

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_FUNCTION, tests -> tests.register(FarOrbits.id("data"), FarOrbitsTests::checkData));
    }

    private static void checkData(GameTestHelper helper) {
        List<String> failures = WorldChecks.checkData(helper.getLevel().getServer());
        helper.assertTrue(failures.isEmpty(), String.join("; ", failures));
        helper.succeed();
    }

    @SubscribeEvent
    public static void verify(ServerStartedEvent event) {
        if (!Boolean.getBoolean("stellaris_far_orbits.verify")) {
            return;
        }
        MinecraftServer server = event.getServer();
        // Generating every destination takes longer than the watchdog allows one tick. Off the server thread, chunk
        // requests wait for the server thread, which keeps ticking meanwhile.
        Thread thread = new Thread(() -> {
            List<String> report = new ArrayList<>();
            List<String> failures = new ArrayList<>();
            try {
                failures.addAll(server.submit(() -> WorldChecks.checkData(server)).join());
                failures.addAll(WorldChecks.checkWorlds(server, report));
            } catch (RuntimeException e) {
                LOGGER.error("Far Orbits verification threw", e);
                failures.add(e.toString());
            }
            report.forEach(line -> LOGGER.info("Far Orbits verification: {}", line));
            if (failures.isEmpty()) {
                LOGGER.info("Far Orbits verification passed");
            } else {
                failures.forEach(failure -> LOGGER.error("Far Orbits verification failed: {}", failure));
            }
            server.halt(false);
        }, "Far Orbits verification");
        thread.setDaemon(true);
        thread.start();
    }
}
