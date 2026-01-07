import { useCharacters } from "@/hooks/use-characters";
import { CharacterCard } from "@/components/CharacterCard";
import { CommandCard } from "@/components/CommandCard";
import { Gamepad2, Trophy, Terminal, Sparkles, Sword } from "lucide-react";
import { motion } from "framer-motion";

export default function Home() {
  const { data: characters, isLoading } = useCharacters();

  // Sort characters by level then XP
  const sortedCharacters = characters?.sort((a, b) => {
    if (b.level !== a.level) return b.level - a.level;
    return b.experience - a.experience;
  });

  return (
    <div className="min-h-screen pb-20">
      {/* Hero Section */}
      <section className="relative overflow-hidden border-b border-white/5 bg-black/40">
        <div className="absolute inset-0 bg-grid-white/[0.02] -z-10" />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 lg:py-32 relative z-10">
          <motion.div 
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-center max-w-3xl mx-auto"
          >
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 text-primary border border-primary/20 text-xs font-bold uppercase tracking-widest mb-6">
              <Sparkles className="w-3 h-3" /> Season 1 Live
            </div>
            <h1 className="text-5xl md:text-7xl font-display font-bold mb-6 tracking-tight text-white">
              Bot <span className="text-gradient">Legends</span>
            </h1>
            <p className="text-xl text-muted-foreground mb-8 leading-relaxed">
              Embark on an epic text-based adventure directly in Discord. 
              Battle monsters, loot dungeons, and climb the leaderboards.
            </p>
            <div className="flex justify-center gap-4">
              <a 
                href="#commands" 
                className="px-8 py-3 bg-white text-black font-bold rounded-lg hover:bg-gray-200 transition-colors flex items-center gap-2"
              >
                <Terminal className="w-4 h-4" />
                Start Playing
              </a>
              <a 
                href="#leaderboard" 
                className="px-8 py-3 bg-white/5 text-white font-bold rounded-lg border border-white/10 hover:bg-white/10 transition-colors flex items-center gap-2"
              >
                <Trophy className="w-4 h-4" />
                View Leaderboard
              </a>
            </div>
          </motion.div>
        </div>
      </section>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 space-y-24">
        
        {/* Commands Section */}
        <section id="commands" className="scroll-mt-24">
          <div className="flex items-center gap-3 mb-8">
            <div className="p-3 rounded-lg bg-primary/10 border border-primary/20">
              <Gamepad2 className="w-6 h-6 text-primary" />
            </div>
            <div>
              <h2 className="text-2xl font-bold text-white">Commands</h2>
              <p className="text-muted-foreground">Master the bot with these essential commands</p>
            </div>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <CommandCard 
              command="!start" 
              description="Begin your journey and create a new character."
              usage="!start"
            />
            <CommandCard 
              command="!status" 
              description="View your current stats, equipment, and level."
              usage="!status"
            />
            <CommandCard 
              command="!explore" 
              description="Venture into the wilderness to find monsters and loot."
              usage="!explore [forest|cave]"
            />
            <CommandCard 
              command="!leaderboard" 
              description="Check the global rankings in Discord."
              usage="!leaderboard"
            />
          </div>
        </section>

        {/* Leaderboard Section */}
        <section id="leaderboard" className="scroll-mt-24">
          <div className="flex items-center justify-between mb-8">
            <div className="flex items-center gap-3">
              <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/20">
                <Trophy className="w-6 h-6 text-emerald-500" />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-white">Leaderboard</h2>
                <p className="text-muted-foreground">Top warriors across all realms</p>
              </div>
            </div>
          </div>

          {isLoading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[1, 2, 3].map((i) => (
                <div key={i} className="h-64 rounded-xl bg-card/40 animate-pulse border border-white/5" />
              ))}
            </div>
          ) : sortedCharacters && sortedCharacters.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {sortedCharacters.map((char, index) => (
                <CharacterCard 
                  key={char.id} 
                  character={char} 
                  rank={index + 1} 
                />
              ))}
            </div>
          ) : (
            <div className="text-center py-24 bg-card/20 rounded-2xl border border-white/5 border-dashed">
              <Sword className="w-12 h-12 text-muted-foreground mx-auto mb-4 opacity-50" />
              <h3 className="text-xl font-bold text-white mb-2">No Heroes Yet</h3>
              <p className="text-muted-foreground max-w-md mx-auto">
                The realm is empty. Be the first to join by typing <code className="text-primary bg-primary/10 px-1 rounded">!start</code> in Discord!
              </p>
            </div>
          )}
        </section>
      </main>
      
      {/* Footer */}
      <footer className="border-t border-white/5 py-12 text-center text-muted-foreground text-sm">
        <p>© 2024 Bot Legends RPG. Built with passion for gamers.</p>
      </footer>
    </div>
  );
}
