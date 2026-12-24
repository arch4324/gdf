package ru.jujutsucraft.campaign;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.network.PacketDistributor;
import ru.jujutsucraft.network.WorldCampaignPayload;

/** Shared, ordered world-story progression. The main campaign is not duplicated per player. */
public final class WorldCampaignService {
    public record StoryEvent(String id, String chapter, String title, String subtitle, String recap, int durationTicks) {}
    private static final List<StoryEvent> EVENTS = List.of(
        new StoryEvent("world_awakening","Пролог","КОГДА СТРАХ ОБРЕТАЕТ ФОРМУ","Проклятия начали проявляться по всему миру.","Первые проклятия стали видимы тем, кто способен ощущать проклятую энергию.",180),
        new StoryEvent("first_sorcerer_contact","Пролог","МИР МАГОВ","Те, кто видит проклятия, больше не могут оставаться в стороне.","Маги начали объединяться против проклятий.",160),
        new StoryEvent("shibuya_blackout","Инцидент в Сибуе","СИБУЯ ПОГРУЖАЕТСЯ ВО ТЬМУ","Граница между людьми и проклятиями начинает исчезать.","В Сибуе начался масштабный инцидент. Район находится в опасности.",220),
        new StoryEvent("gojo_sealed","Инцидент в Сибуе","СИЛЬНЕЙШИЙ МАГ ЗАПЕЧАТАН","Теперь исход Сибуи зависит от остальных.","Годжо запечатан. Его освобождение стало общей целью магов.",200),
        new StoryEvent("shibuya_aftermath","Инцидент в Сибуе","ПОСЛЕ НОЧИ","Мир магов уже не станет прежним.","Инцидент в Сибуе завершён. Начался период последствий.",180),
        new StoryEvent("recovery_and_preparation","Подготовка","ПЕРЕД РЕШАЮЩЕЙ БИТВОЙ","Маги собирают силы и готовят общий план.","Началась подготовка к решающему столкновению.",180),
        new StoryEvent("shinjuku_gathering","Разборка в Синдзюку","ВСЕ ПУТИ ВЕДУТ В СИНДЗЮКУ","На кону — будущее мира.","Началось мировое противостояние в Синдзюку.",200),
        new StoryEvent("gojo_returns","Разборка в Синдзюку","СИЛЬНЕЙШИЙ ВОЗВРАЩАЕТСЯ","Запечатанная эпоха закончилась.","Годжо освобождён и вернулся в мировую битву.",220),
        new StoryEvent("strongest_curse_revealed","Разборка в Синдзюку","ВОПЛОЩЕНИЕ СИЛЬНЕЙШЕГО ПРОКЛЯТИЯ","Перед вами — Король проклятий.","Сукуна вступил в решающее противостояние.",240),
        new StoryEvent("shinjuku_final_operation","Разборка в Синдзюку","ПОСЛЕДНЯЯ ОПЕРАЦИЯ","Один за другим маги вступают в бой.","Маги начали общую финальную операцию.",220),
        new StoryEvent("shinjuku_aftermath","Разборка в Синдзюку","ПОСЛЕДСТВИЯ","Битва завершена. История продолжается.","Арка Синдзюку завершена. Мир перешёл к последствиям.",220)
    );
    private WorldCampaignService() {}
    public static WorldCampaignData data(MinecraftServer server) {
        return server.getLevel(Level.OVERWORLD).getDataStorage().computeIfAbsent(WorldCampaignData.FACTORY, WorldCampaignData.DATA_NAME);
    }
    public static List<StoryEvent> events() { return EVENTS; }
    public static StoryEvent current(MinecraftServer server) {
        int i = data(server).eventIndex();
        return i >= 0 && i < EVENTS.size() ? EVENTS.get(i) : null;
    }
    public static boolean advance(MinecraftServer server) {
        WorldCampaignData state = data(server);
        int next = state.eventIndex() + 1;
        if (next >= EVENTS.size()) return false;
        StoryEvent event = EVENTS.get(next);
        state.advanceTo(next, event.id());
        PacketDistributor.sendToAllPlayers(new WorldCampaignPayload(event.chapter(), event.id(), event.title(),
                event.subtitle(), event.recap(), event.durationTicks(), state.revision(), true));
        server.getPlayerList().broadcastSystemMessage(Component.literal("§5[Мировая история] §d" + event.chapter() + " §f— " + event.title()), false);
        return true;
    }
    public static void startOrSync(ServerPlayer player) {
        if (data(player.getServer()).eventIndex() < 0) advance(player.getServer());
        else sync(player);
    }
    public static void onNpcConversation(ServerPlayer player) {
        WorldCampaignData state = data(player.getServer());
        if (state.eventIndex() == 0 && state.addContribution("npc_conversations", 1) >= 5) advance(player.getServer());
    }
    public static void sync(ServerPlayer player) {
        WorldCampaignData state = data(player.getServer());
        StoryEvent event = current(player.getServer());
        if (event == null) PacketDistributor.sendToPlayer(player, new WorldCampaignPayload("","",
                "ХРОНИКА ПРОКЛЯТОГО МИРА","Сюжет ещё не начался.","",0,state.revision(),false));
        else PacketDistributor.sendToPlayer(player, new WorldCampaignPayload(event.chapter(),event.id(),
                event.title(),event.subtitle(),event.recap(),0,state.revision(),false));
    }
}