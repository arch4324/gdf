package ru.jujutsucraft.campaign;

import java.util.Objects;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;

/** Overworld-persistent source of truth for the shared story. */
public final class WorldCampaignData extends SavedData {
    public static final String DATA_NAME = "jujutsucraft_world_campaign";
    public static final Factory<WorldCampaignData> FACTORY =
            new Factory<>(WorldCampaignData::new, WorldCampaignData::load, DataFixTypes.LEVEL);
    private int eventIndex = -1;
    private int revision;
    private String lastEventId = "";
    private final java.util.Map<String, Integer> contributions = new java.util.HashMap<>();

    public WorldCampaignData() {}
    private WorldCampaignData(CompoundTag tag, HolderLookup.Provider registries) {
        eventIndex = Math.max(-1, tag.getInt("event_index"));
        revision = Math.max(0, tag.getInt("revision"));
        lastEventId = Objects.requireNonNullElse(tag.getString("last_event_id"), "");
        if (tag.contains("contributions", net.minecraft.nbt.Tag.TAG_COMPOUND)) {
            CompoundTag stored = tag.getCompound("contributions");
            for (String key : stored.getAllKeys()) contributions.put(key, Math.max(0, stored.getInt(key)));
        }
    }
    public static WorldCampaignData load(CompoundTag tag, HolderLookup.Provider registries) {
        return new WorldCampaignData(tag, registries);
    }
    @Override public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        tag.putInt("schema_version", 1);
        tag.putInt("event_index", eventIndex);
        tag.putInt("revision", revision);
        tag.putString("last_event_id", lastEventId);
        CompoundTag stored = new CompoundTag();
        contributions.forEach(stored::putInt);
        tag.put("contributions", stored);
        return tag;
    }
    public int eventIndex() { return eventIndex; }
    public int revision() { return revision; }
    public String lastEventId() { return lastEventId; }
    public int contribution(String key) { return contributions.getOrDefault(key, 0); }
    public int addContribution(String key, int amount) {
        if (amount <= 0 || key == null || key.isBlank()) return contribution(key);
        int updated = contribution(key) + amount;
        contributions.put(key, updated);
        setDirty();
        return updated;
    }
    public void advanceTo(int nextIndex, String eventId) {
        if (nextIndex <= eventIndex) return;
        eventIndex = nextIndex;
        lastEventId = Objects.requireNonNullElse(eventId, "");
        revision++;
        setDirty();
    }
}