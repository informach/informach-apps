import { type AnchorHTMLAttributes, forwardRef } from "react";
import { Link as RouterLink } from "react-router";

type Props = Omit<AnchorHTMLAttributes<HTMLAnchorElement>, "href"> & {
  href: string | { pathname?: string; search?: string; hash?: string };
  prefetch?: boolean | null;
  scroll?: boolean;
  replace?: boolean;
};

/** O `next/link` em cima do react-router. Endereço externo vira um `<a>` comum. */
const Link = forwardRef<HTMLAnchorElement, Props>(function Link(
  { href, prefetch: _p, scroll: _s, replace, ...resto },
  ref,
) {
  const destino =
    typeof href === "string"
      ? href
      : `${href.pathname ?? ""}${href.search ?? ""}${href.hash ?? ""}`;
  if (/^[a-z]+:/i.test(destino)) return <a ref={ref} href={destino} {...resto} />;
  return <RouterLink ref={ref} to={destino} replace={replace} {...resto} />;
});

export default Link;
