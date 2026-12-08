import { SALES_PAUSED, SALES_PAUSED_LABEL, SALES_PAUSED_TEXT } from "@informach/config/sales";
import { ArrowRight, Check } from "lucide-react";
import Link from "next/link";
import {
  ANNUAL_SAVINGS,
  ANNUAL_SAVINGS_PCT,
  MONTHLY_CREDITS,
  PRICING,
  WHOLE_PRICES,
} from "@/features/billing/plans-content";
import { TRIAL_CREDITS, TRIAL_DAYS } from "@/features/kitchen/trial";
import { FREE_RECIPE_LIMIT } from "@/features/recipes/limits";

const PRO = [
  "Semana com mesa e marmitas, quantas semanas quiser",
  "Lista do mercado somada, com despensa",
  "Modo cozinha e repetir a semana",
  "Receitas sem limite",
  `${MONTHLY_CREDITS} créditos de IA por mês, compartilhados entre os apps, sem acumular`,
  `Todos os apps do Compasso, para até ${COMPASSO_POLICY.capacity.adults} adultos e ${COMPASSO_POLICY.capacity.dependents} dependentes`,
];

const FREE = [
  `Até ${FREE_RECIPE_LIMIT} receitas escritas do seu jeito`,
  "Modo cozinha em todas as suas receitas",
  "As semanas e listas que você já montou",
  "Mandar receita pelo WhatsApp",
];

const CYCLES = [
  {
    value: "anual",
    price: WHOLE_PRICES.annual,
    period: "por ano",
    note: `Equivale a ${PRICING.annual.price} por mês. Você economiza ${ANNUAL_SAVINGS} em relação a 12 mensalidades.`,
    cta: "Conhecer o Compasso anual",
  },
  {
    value: "mensal",
    price: WHOLE_PRICES.monthly,
    period: "por mês",
    note: "Cobrado todo mês. Cancele pela conta quando quiser.",
    cta: "Conhecer o Compasso mensal",
  },
] as const;

function FeatureList({ items }: { items: readonly string[] }) {
  return (
    <ul>
      {items.map((feature) => (
        <li key={feature}>
          <Check size={18} strokeWidth={2.6} aria-hidden />
          <span>{feature}</span>
        </li>
      ))}
    </ul>
  );
}

export function Pricing() {
  return (
    <section id="planos" className="pricing-section" aria-labelledby="pricing-title">
      <div className="landing-shell landing-section">
        <div className="pricing-intro">
          <p className="landing-eyebrow">Planos</p>
          <h2 className="landing-title" id="pricing-title">
            Comece grátis. Fique se a semana ficar mais leve.
          </h2>
        </div>
        <ol className="pricing-steps">
          <li>
            <span>Ative na Minha conta</span>
            <strong>{TRIAL_DAYS} dias para planejar</strong>
            <p>
              Teste compartilhado do Compasso, com receitas sem limite e {TRIAL_CREDITS} créditos de
              IA para todos os apps. Sem cartão e sem renovação automática.
            </p>
          </li>
          <li>
            <span>Depois de {TRIAL_DAYS} dias</span>
            <strong>Sem assinar, vira Free</strong>
            <p>
              Suas receitas, o preparo e as listas ficam. As recargas de IA continuam disponíveis.
            </p>
          </li>
          <li>
            <span>Quando quiser</span>
            <strong>Assine o Compasso</strong>
            <p>
              Uma assinatura para os apps web incluídos. Cancele pela Minha conta quando quiser.
            </p>
          </li>
        </ol>
        <div className="pricing-grid">
          {/* Native radios switch the cycle, so the offer also works without JavaScript. */}
          <article className="landing-plan landing-plan-pro" aria-labelledby="pro-title">
            <div className="plan-head">
              <h3 id="pro-title">Compasso</h3>
              <fieldset hidden={SALES_PAUSED} className="plan-cycle">
                <legend className="sr-only">Ciclo de cobrança</legend>
                <label>
                  <input type="radio" name="ciclo-pro" value="mensal" />
                  Mensal
                </label>
                <label>
                  <input type="radio" name="ciclo-pro" value="anual" defaultChecked />
                  Anual · economize {ANNUAL_SAVINGS_PCT}%
                </label>
              </fieldset>
            </div>
            {SALES_PAUSED ? (
              <>
                <div className="plan-cycle-price">
                  <p className="plan-price">{SALES_PAUSED_LABEL}</p>
                  <p className="plan-billing-note">{SALES_PAUSED_TEXT}</p>
                </div>
                <FeatureList items={PRO} />
              </>
            ) : (
              <>
                {CYCLES.map((cycle) => (
                  <div key={cycle.value} className="plan-cycle-price" data-cycle={cycle.value}>
                    <p className="plan-price">
                      {cycle.price}
                      <span className="plan-period">{cycle.period}</span>
                    </p>
                    <p className="plan-billing-note">{cycle.note}</p>
                  </div>
                ))}
                <FeatureList items={PRO} />
                {CYCLES.map((cycle) => (
                  <Link
                    key={cycle.value}
                    data-cycle={cycle.value}
                    className="landing-button landing-button-primary plan-cta"
                    href={`/signup?plan=pro&cycle=${cycle.value}`}
                  >
                    {cycle.cta}
                  </Link>
                ))}
              </>
            )}
          </article>
          <article className="landing-plan landing-plan-free" aria-labelledby="free-title">
            <div className="plan-head">
              <h3 id="free-title">Cozya Free</h3>
            </div>
            <div className="plan-cycle-price">
              <p className="plan-price">R$ 0</p>
              <p className="plan-billing-note">
                É onde a conta fica se você não assinar depois do teste.
              </p>
            </div>
            <FeatureList items={FREE} />
            <Link href="/signup" className="landing-button landing-button-outline plan-cta">
              Começar grátis <ArrowRight size={18} aria-hidden />
            </Link>
          </article>
        </div>
        <p className="pricing-credit-note">
          O custo da IA aparece antes de cada uso; fotos e operações maiores podem consumir mais.
          Recargas não vencem. Escrever, planejar, montar a lista e cozinhar não usam créditos. Suas
          receitas continuam pessoais, mesmo com a assinatura compartilhada. Recreio, Morada e Suíte
          Edi são separados.
        </p>
      </div>
    </section>
  );
}

import { COMPASSO_POLICY } from "@informach/config/collections";
