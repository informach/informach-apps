/** A barra do app web, com "Ajustes" no lugar de "Conta e plano". */
import { ChartNoAxesColumn, Dumbbell, House, ListChecks, Settings } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Avatar } from "@/components/avatar";

const TABS = [
  { href: "/inicio", label: "Início", icon: House },
  { href: "/treinos", label: "Treinos", icon: ListChecks },
  { href: "/exercicios", label: "Exercícios", icon: Dumbbell },
  { href: "/progresso", label: "Progresso", icon: ChartNoAxesColumn },
] as const;

export function TopNav({ profile }: { profile: { name: string; color: string } }) {
  const path = usePathname();
  return (
    <header className="topbar">
      <Link href="/inicio" className="brand">
        <i />
        Bora Treinar
      </Link>
      <span className="spacer" />
      <nav className="tabs" aria-label="Seções">
        {TABS.map((t) => (
          <Link
            key={t.href}
            href={t.href}
            className="tab"
            aria-current={path.startsWith(t.href) ? "page" : undefined}
          >
            <t.icon size={18} />
            {t.label}
          </Link>
        ))}
      </nav>
      <span className="spacer" />
      <Link href="/conta" className="icon-btn" aria-label="Ajustes" title="Ajustes">
        <Settings size={20} />
      </Link>
      <Link href="/perfis" className="tab" title="Trocar perfil" aria-label="Trocar perfil">
        <Avatar profile={profile} />
      </Link>
    </header>
  );
}
