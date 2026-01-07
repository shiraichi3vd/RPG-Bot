import { type Character } from "@shared/schema";
import { StatBar } from "./StatBar";
import { Shield, Sword, Brain, Activity, Skull } from "lucide-react";
import { motion } from "framer-motion";

interface CharacterCardProps {
  character: Character;
  rank: number;
}

export function CharacterCard({ character, rank }: CharacterCardProps) {
  const getGradient = (charClass: string) => {
    switch (charClass.toLowerCase()) {
      case "warrior": return "from-red-500/20 to-orange-600/20 border-red-500/30 hover:border-red-500/60";
      case "mage": return "from-blue-500/20 to-indigo-600/20 border-blue-500/30 hover:border-blue-500/60";
      case "rogue": return "from-emerald-500/20 to-green-600/20 border-emerald-500/30 hover:border-emerald-500/60";
      default: return "from-purple-500/20 to-pink-600/20 border-purple-500/30 hover:border-purple-500/60";
    }
  };

  const getClassColor = (charClass: string) => {
    switch (charClass.toLowerCase()) {
      case "warrior": return "text-red-400";
      case "mage": return "text-blue-400";
      case "rogue": return "text-emerald-400";
      default: return "text-purple-400";
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className={`
        relative overflow-hidden rounded-xl p-6 transition-all duration-300
        bg-gradient-to-br ${getGradient(character.charClass)}
        border backdrop-blur-sm group
      `}
    >
      <div className="absolute top-0 right-0 p-4 opacity-10 group-hover:opacity-20 transition-opacity">
        <div className="text-8xl font-display font-bold leading-none select-none">
          {rank}
        </div>
      </div>

      <div className="relative z-10">
        <div className="flex items-start justify-between mb-6">
          <div>
            <div className={`text-xs font-bold uppercase tracking-widest mb-1 ${getClassColor(character.charClass)}`}>
              Lvl {character.level} {character.charClass}
            </div>
            <h3 className="text-2xl font-bold font-display text-white group-hover:text-primary transition-colors">
              {character.name}
            </h3>
            {character.isDead && (
              <span className="inline-flex items-center gap-1 mt-2 px-2 py-0.5 rounded bg-red-500/20 text-red-400 text-xs font-bold uppercase border border-red-500/30">
                <Skull className="w-3 h-3" /> Fallen
              </span>
            )}
          </div>
        </div>

        <div className="space-y-3">
          <StatBar 
            label="STR" 
            value={character.stats.strength} 
            color="bg-red-500" 
            icon={<Sword className="w-3 h-3 text-red-400" />}
          />
          <StatBar 
            label="DEX" 
            value={character.stats.dexterity} 
            color="bg-emerald-500" 
            icon={<Activity className="w-3 h-3 text-emerald-400" />}
          />
          <StatBar 
            label="INT" 
            value={character.stats.intelligence} 
            color="bg-blue-500" 
            icon={<Brain className="w-3 h-3 text-blue-400" />}
          />
          <StatBar 
            label="CON" 
            value={character.stats.constitution} 
            color="bg-amber-500" 
            icon={<Shield className="w-3 h-3 text-amber-400" />}
          />
        </div>

        <div className="mt-6 pt-4 border-t border-white/10 flex justify-between text-sm text-muted-foreground">
          <span>XP</span>
          <span className="text-white font-mono">{character.experience.toLocaleString()}</span>
        </div>
      </div>
    </motion.div>
  );
}
