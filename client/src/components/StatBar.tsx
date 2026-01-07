import { motion } from "framer-motion";

interface StatBarProps {
  label: string;
  value: number;
  max?: number;
  color?: string;
  icon?: React.ReactNode;
}

export function StatBar({ label, value, max = 20, color = "bg-blue-500", icon }: StatBarProps) {
  const percentage = Math.min((value / max) * 100, 100);

  return (
    <div className="w-full space-y-1">
      <div className="flex justify-between text-xs font-bold uppercase tracking-wider text-muted-foreground">
        <span className="flex items-center gap-1">
          {icon}
          {label}
        </span>
        <span className="text-foreground">{value}</span>
      </div>
      <div className="h-2 w-full bg-secondary/50 rounded-full overflow-hidden border border-white/5">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${percentage}%` }}
          transition={{ duration: 0.8, ease: "easeOut" }}
          className={`h-full ${color} shadow-[0_0_10px_rgba(var(--primary),0.5)]`}
        />
      </div>
    </div>
  );
}
