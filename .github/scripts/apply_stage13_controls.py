#!/usr/bin/env python3
"""Stage 13: hold guard, backstep combo, Simple Domain and RCT controls."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1]).resolve()
if not (root / "build.gradle").is_file():
    raise SystemExit(f"Not a JUJUTSU CRAFT project root: {root}")

def replace(rel, old, new, count=1):
    path = root / rel
    source = path.read_text(encoding="utf-8")
    found = source.count(old)
    if found < count:
        raise SystemExit(f"Expected {count} occurrence(s) in {rel}, found {found}: {old[:100]!r}")
    path.write_text(source.replace(old, new, count), encoding="utf-8")

# Use vanilla movement/guard inputs instead of stealing vanilla drop/crouch hotkeys.
replace("src/main/java/ru/jujutsucraft/client/ClientModEvents.java",
        '    public static final KeyMapping DASH = key("key.jujutsucraft.dash", GLFW.GLFW_KEY_LEFT_ALT);\n', '')
replace("src/main/java/ru/jujutsucraft/client/ClientModEvents.java",
        '    public static final KeyMapping GUARD = key("key.jujutsucraft.guard", GLFW.GLFW_KEY_H);',
        '    public static final KeyMapping SIMPLE_DOMAIN = key("key.jujutsucraft.simple_domain", GLFW.GLFW_KEY_G);\n    public static final KeyMapping RCT = key("key.jujutsucraft.rct", GLFW.GLFW_KEY_M);')
replace("src/main/java/ru/jujutsucraft/client/ClientModEvents.java",
        'event.register(OPEN_MENU); event.register(SKILL_USE); event.register(SKILL_NEXT); event.register(DASH); event.register(M1); event.register(M2); event.register(GUARD);',
        'event.register(OPEN_MENU); event.register(SKILL_USE); event.register(SKILL_NEXT); event.register(SIMPLE_DOMAIN); event.register(RCT); event.register(M1); event.register(M2);')

replace("src/main/java/ru/jujutsucraft/client/ClientGameEvents.java",
        'public final class ClientGameEvents {\n    private ClientGameEvents() {}',
        'public final class ClientGameEvents {\n    private static boolean guardHeld;\n    private static boolean backstepHeld;\n    private ClientGameEvents() {}')
replace("src/main/java/ru/jujutsucraft/client/ClientGameEvents.java",
        '''        if (mc.player == null || mc.level == null) return;
        while (ClientModEvents.SKILL_USE.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability", 0));
        while (ClientModEvents.SKILL_NEXT.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability_next", 0));
        while (ClientModEvents.DASH.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("dash", 0));
        while (ClientModEvents.M1.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("m1", 0));
        while (ClientModEvents.M2.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("m2", 0));
        while (ClientModEvents.GUARD.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("guard", 0));''',
        '''        if (mc.player == null || mc.level == null) { guardHeld = false; backstepHeld = false; return; }
        boolean guardDown = mc.screen == null && mc.options.keyShift.isDown();
        if (guardDown != guardHeld) {
            guardHeld = guardDown;
            PacketDistributor.sendToServer(new ActionPayload(guardDown ? "guard_start" : "guard_stop", 0));
        }
        boolean backstepDown = mc.screen == null && mc.options.keyDown.isDown() && mc.options.keyJump.isDown();
        if (backstepDown && !backstepHeld) PacketDistributor.sendToServer(new ActionPayload("dash", 0));
        backstepHeld = backstepDown;
        while (ClientModEvents.SKILL_USE.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability", 0));
        while (ClientModEvents.SKILL_NEXT.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("ability_next", 0));
        while (ClientModEvents.SIMPLE_DOMAIN.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("simple_domain", 0));
        while (ClientModEvents.RCT.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("rct", 0));
        while (ClientModEvents.M1.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("m1", 0));
        while (ClientModEvents.M2.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("m2", 0));''')

# Make guard a press-and-hold server state while preserving the parry startup window.
const_placeholder = 0
