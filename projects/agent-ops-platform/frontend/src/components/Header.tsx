import Link from "next/link";
import { Bot, Github, Linkedin, Mail } from "lucide-react";
import { isExternalUrl, site } from "@/lib/site";

const nav = [
  { href: "/", label: "Overview" },
  { href: "/demo", label: "Live Demo" },
  { href: "/architecture", label: "Architecture" },
];

export function Header() {
  return (
    <header className="sticky top-0 z-50 border-b border-surface-border/80 bg-surface/80 backdrop-blur-md">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
        <Link href="/" className="flex items-center gap-2 font-semibold tracking-tight">
          <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-accent/20 text-accent">
            <Bot className="h-5 w-5" />
          </span>
          <span>Agent Ops</span>
        </Link>
        <nav className="hidden items-center gap-6 text-sm text-slate-400 md:flex">
          {nav.map((item) => (
            <Link key={item.href} href={item.href} className="hover:text-white">
              {item.label}
            </Link>
          ))}
        </nav>
        <div className="flex items-center gap-2">
          {isExternalUrl(site.github) && (
            <a href={site.github} className="btn-ghost hidden p-2 sm:inline-flex" aria-label="GitHub">
              <Github className="h-4 w-4" />
            </a>
          )}
          {isExternalUrl(site.linkedin) && (
            <a href={site.linkedin} className="btn-ghost hidden p-2 sm:inline-flex" aria-label="LinkedIn">
              <Linkedin className="h-4 w-4" />
            </a>
          )}
          <a href={`mailto:${site.email}`} className="btn-ghost hidden p-2 sm:inline-flex" aria-label="Email">
            <Mail className="h-4 w-4" />
          </a>
          <Link href="/demo" className="btn-primary text-sm">
            Try demo
          </Link>
        </div>
      </div>
    </header>
  );
}
