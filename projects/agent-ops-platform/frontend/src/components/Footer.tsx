import { site } from "@/lib/site";

export function Footer() {
  return (
    <footer className="mt-24 border-t border-surface-border py-10 text-center text-sm text-slate-500">
      <p>
        {site.name} · {site.title}
      </p>
      <p className="mt-1">
        <a href={`mailto:${site.email}`} className="text-slate-400 hover:text-white">
          {site.email}
        </a>
      </p>
      <p className="mt-2 text-xs">
        Original work · FastAPI, Next.js, PgVector · MIT License
      </p>
    </footer>
  );
}
