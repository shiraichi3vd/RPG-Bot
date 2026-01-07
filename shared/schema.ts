import { pgTable, text, serial, integer, jsonb, boolean } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod";

export const characters = pgTable("characters", {
  id: serial("id").primaryKey(),
  discordId: text("discord_id").notNull().unique(),
  name: text("name").notNull(),
  charClass: text("char_class").notNull(), // 'warrior', 'mage', 'rogue'
  level: integer("level").default(1).notNull(),
  experience: integer("experience").default(0).notNull(),
  stats: jsonb("stats").$type<{
    strength: number;
    dexterity: number;
    intelligence: number;
    constitution: number;
  }>().notNull(),
  isDead: boolean("is_dead").default(false).notNull(),
});

export const insertCharacterSchema = createInsertSchema(characters).omit({ 
  id: true, 
  level: true, 
  experience: true, 
  isDead: true 
});

export type Character = typeof characters.$inferSelect;
export type InsertCharacter = z.infer<typeof insertCharacterSchema>;

// API Types
export type CharacterResponse = Character;
export type LeaderboardResponse = Character[];
