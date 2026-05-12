import { LucideIcon } from "lucide-react";
import { HTMLAttributes, ReactNode } from "react";
import { motion } from "framer-motion";

export function GlassPanel({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`glass-panel ${className}`.trim()}>{children}</div>;
}

export function Eyebrow({ children }: { children: ReactNode }) {
  return <p className="section-eyebrow">{children}</p>;
}

export function PrimaryButton({
  children,
  className = "",
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button className={`btn-primary ${className}`.trim()} {...props}>
      {children}
    </button>
  );
}

export function SecondaryButton({
  children,
  className = "",
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button className={`btn-secondary ${className}`.trim()} {...props}>
      {children}
    </button>
  );
}

export function StatTile({
  icon: Icon,
  label,
  value,
  helper,
}: {
  icon: LucideIcon;
  label: string;
  value: string;
  helper: string;
}) {
  return (
    <motion.div whileHover={{ y: -4 }} className="metric-tile">
      <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-white/10 text-white">
        <Icon size={18} />
      </div>
      <div className="mt-4 text-xs uppercase tracking-[0.24em] text-white/55">{label}</div>
      <div className="mt-2 text-3xl font-semibold text-white">{value}</div>
      <div className="mt-2 text-sm text-white/60">{helper}</div>
    </motion.div>
  );
}

export function SectionTitle({ eyebrow, title, body }: { eyebrow: string; title: string; body: string }) {
  return (
    <div className="max-w-3xl">
      <Eyebrow>{eyebrow}</Eyebrow>
      <h2 className="mt-4 text-3xl font-semibold tracking-tight md:text-5xl">{title}</h2>
      <p className="mt-4 text-sm leading-7 text-[var(--muted)] md:text-base">{body}</p>
    </div>
  );
}

export function Badge({ children, muted = false }: { children: ReactNode; muted?: boolean }) {
  return <span className={muted ? "badge-muted" : "badge-pill"}>{children}</span>;
}

export function LoaderCard() {
  return <div className="skeleton-card" aria-hidden="true" />;
}

export function HoverCard({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <motion.div whileHover={{ y: -8, scale: 1.01 }} transition={{ type: "spring", stiffness: 220, damping: 18 }} className={className}>
      {children}
    </motion.div>
  );
}

export function FieldShell({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`field-shell ${className}`.trim()}>{children}</div>;
}

export function Divider() {
  return <div className="h-px bg-white/10" />;
}

export function EmptyState({
  title,
  body,
  action,
}: {
  title: string;
  body: string;
  action?: ReactNode;
}) {
  return (
    <GlassPanel className="text-center">
      <div className="mx-auto max-w-md py-10">
        <div className="text-xl font-semibold">{title}</div>
        <p className="mt-3 text-sm text-[var(--muted)]">{body}</p>
        {action ? <div className="mt-6">{action}</div> : null}
      </div>
    </GlassPanel>
  );
}

export function GradientBorder({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <div className={`gradient-border ${className}`.trim()}>{children}</div>;
}

export function Dot({ className = "" }: HTMLAttributes<HTMLSpanElement>) {
  return <span className={`inline-block h-2 w-2 rounded-full bg-emerald-400 ${className}`.trim()} />;
}
