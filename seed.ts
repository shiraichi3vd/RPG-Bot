import { storage } from "./server/storage";

async function seed() {
  console.log("Seeding characters...");
  const existing = await storage.getCharacters();
  if (existing.length === 0) {
    await storage.createCharacter({
      discordId: "123456789",
      name: "Arthur",
      charClass: "Warrior",
      stats: { strength: 15, dexterity: 8, intelligence: 5, constitution: 12 }
    });
    await storage.createCharacter({
      discordId: "987654321",
      name: "Merlin",
      charClass: "Mage",
      stats: { strength: 5, dexterity: 10, intelligence: 18, constitution: 8 }
    });
    console.log("Seed data created.");
  } else {
    console.log("Database already has data, skipping seed.");
  }
}

seed().catch(console.error);
