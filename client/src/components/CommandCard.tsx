import { motion } from "framer-motion";
import { Copy } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

interface CommandCardProps {
  command: string;
  description: string;
  usage?: string;
}

export function CommandCard({ command, description, usage }: CommandCardProps) {
  const { toast } = useToast();

  const handleCopy = () => {
    navigator.clipboard.writeText(command);
    toast({
      title: "Copied!",
      description: `Command ${command} copied to clipboard`,
    });
  };

  return (
    <motion.div
      whileHover={{ scale: 1.02 }}
      className="bg-card/40 border border-white/5 rounded-lg p-4 hover:border-primary/50 transition-colors group"
    >
      <div className="flex items-center justify-between mb-2">
        <code 
          className="text-primary font-mono font-bold bg-primary/10 px-2 py-1 rounded cursor-pointer hover:bg-primary/20 transition-colors"
          onClick={handleCopy}
        >
          {command}
        </code>
        <button 
          onClick={handleCopy}
          className="text-muted-foreground hover:text-white transition-colors opacity-0 group-hover:opacity-100"
        >
          <Copy className="w-4 h-4" />
        </button>
      </div>
      <p className="text-sm text-muted-foreground mb-2">{description}</p>
      {usage && (
        <div className="text-xs text-muted-foreground/60 font-mono mt-2 pt-2 border-t border-white/5">
          Usage: {usage}
        </div>
      )}
    </motion.div>
  );
}
