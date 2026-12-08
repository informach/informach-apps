import { SALES_PAUSED, SALES_PAUSED_LABEL } from "@informach/config/sales";
import { expect, test } from "@playwright/test";

test.setTimeout(120_000);

const DAY = /(seg|ter|qua|qui|sex|sáb|dom), \d+/;

test("demo keeps school deadlines intact, supports keyboard and emits bounded analytics", async ({
  page,
}) => {
  const events: Record<string, unknown>[] = [];
  const errors: string[] = [];
  const providerRequests: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  page.on("request", (request) => {
    if (/\/api\/(ai|recados)/.test(new URL(request.url()).pathname))
      providerRequests.push(request.url());
  });
  await page.route("**/api/product-event", (route) => {
    events.push(route.request().postDataJSON());
    return route.fulfill({ status: 204 });
  });
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText(
    "não precisa morar na sua cabeça",
  );
  await expect.poll(() => events.filter((e) => e.event === "landing_view").length).toBe(1);

  const demo = page.locator("#demonstracao");
  // O cartaz de provas abre a demonstração: uma atividade por matéria.
  await expect(demo.getByText("A Agenda achou 4 atividades para a Clara")).toBeVisible();
  await expect(demo.getByText(/Inglês não está nas matérias da Clara/)).toBeVisible();

  // Passeio: a autorização tem a data da escola; o boné não tem data, e
  // planejar para a véspera é uma decisão da família, dita como tal.
  await demo.getByRole("button", { name: "Passeio", exact: true }).click();
  await expect(demo.getByText("A Agenda achou 3 atividades para a Clara")).toBeVisible();
  const bone = demo.locator("li").filter({ hasText: "Separar boné e garrafa" });
  await expect(bone).toContainText("a confirmar");
  await expect(bone).toContainText("o recado não diz quando");
  const plan = demo.getByRole("button", { name: "Planejar para a véspera" });
  await plan.focus();
  await page.keyboard.press("Enter");
  await expect(plan).toHaveCount(0);
  await expect(bone).toContainText(DAY);
  await expect(bone).toContainText("planejado por vocês");
  await expect(
    demo.locator("li").filter({ hasText: "Enviar autorização do passeio" }),
  ).toContainText("a escola disse");

  // Tirar e Manter pelo teclado, e o botão de salvar acompanha a conta.
  const remove = demo.getByRole("button", { name: "Tirar: Passeio ao museu" });
  await remove.focus();
  await page.keyboard.press("Space");
  await expect(demo.getByRole("button", { name: "Manter: Passeio ao museu" })).toBeVisible();
  await expect(demo.getByRole("button", { name: "Salvar 2 atividades" })).toBeVisible();
  await demo.getByRole("button", { name: "Manter: Passeio ao museu" }).click();
  await demo.getByRole("button", { name: "Salvar 3 atividades" }).click();
  await expect(demo.getByText("Salvo na semana da Clara")).toBeVisible();
  await expect(demo.getByText("Assim fica a semana.")).toBeVisible();
  await expect(demo.getByText("Passeio ao museu", { exact: true })).toBeVisible();
  await demo.getByRole("button", { name: "Recomeçar o teste" }).click();

  // O cartaz vai além de sete dias: as quatro provas continuam no salvo, cada
  // uma no seu dia. Era uma grade de sete dias e três delas sumiam.
  await demo.getByRole("button", { name: "Cartaz de provas", exact: true }).click();
  await demo.getByRole("button", { name: "Salvar 4 atividades" }).click();
  for (const title of [
    "Prova de Português",
    "Prova de Matemática",
    "Prova de Ciências",
    "Prova de Inglês",
  ])
    await expect(demo.getByText(title, { exact: true })).toBeVisible();
  await expect(demo.locator("li").filter({ hasText: "Prova de Inglês" })).toContainText(DAY);

  await demo.getByRole("button", { name: "Recomeçar o teste" }).click();
  await demo.getByRole("button", { name: "Lista de material", exact: true }).click();
  await expect(demo.getByText("A Agenda achou 1 atividade para a Clara")).toBeVisible();

  await expect.poll(() => events.filter((e) => e.action === "complete").length).toBe(2);
  expect(events.filter((e) => e.action === "plan")).toHaveLength(1);
  expect(events.filter((e) => e.event === "landing_view")).toHaveLength(1);
  expect(events.every((e) => e.variant === "compasso-v1")).toBe(true);
  expect(providerRequests).toEqual([]);
  expect(errors).toEqual([]);
});

for (const selection of ["free", "monthly", "annual"] as const) {
  test(`signup preserves selection: ${selection}`, async ({ page }) => {
    const events: Record<string, unknown>[] = [];
    await page.route("**/api/product-event", (route) => {
      events.push(route.request().postDataJSON());
      return route.fulfill({ status: 204 });
    });
    await page.goto("/");
    const pricing = page.locator("#planos");
    if (SALES_PAUSED) {
      // Venda pausada: o cartão do Compasso diz isso no lugar do preço, sem link
      // de assinar, e o seletor de ciclo fica escondido. Só a conta grátis segue.
      await expect(pricing).toContainText(SALES_PAUSED_LABEL);
      await expect(pricing.getByRole("link", { name: "Conhecer o Compasso" })).toHaveCount(0);
      if (selection !== "free") return;
      // O seletor escondido continua dizendo quando a página hidratou.
      await expect(
        pricing.getByRole("button", { name: "Mensal", exact: true, includeHidden: true }),
      ).toBeEnabled();
    } else {
      await expect(pricing.getByRole("button", { name: "Mensal", exact: true })).toHaveAttribute(
        "aria-pressed",
        "true",
      );
      // O seletor só habilita depois da hidratação: daí em diante o clique conta
      // e o rastreador da página já está ouvindo os botões.
      await expect(pricing.getByRole("button", { name: "Mensal", exact: true })).toBeEnabled();
      await expect(pricing).toContainText("49,90");
      if (selection === "annual") {
        await pricing.getByRole("button", { name: /^Anual/ }).click();
        await expect(pricing).toContainText("499,00");
        await expect(pricing).toContainText("41,58");
      }
    }
    const cta =
      selection === "free"
        ? page.locator('[data-landing-placement="hero"]')
        : pricing.getByRole("link", { name: "Conhecer o Compasso" });
    await cta.click();
    const destination =
      selection === "free"
        ? "/dashboard"
        : `/upgrade?cycle=${selection === "annual" ? "anual" : "mensal"}`;
    await expect(page).toHaveURL(new RegExp(`/login\\?next=${encodeURIComponent(destination)}$`));
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("Sua conta compartilhada");
    await expect(
      page.getByRole("button", { name: "Continuar com minha conta", exact: true }),
    ).toBeVisible();
    await expect.poll(() => events.filter((e) => e.event === "landing_cta").length).toBe(1);
    expect(events.find((e) => e.event === "landing_cta")).toMatchObject({
      firstCta: true,
      placement: selection === "free" ? "hero" : "pricing",
      selection: selection === "free" ? { plan: "free" } : { plan: "compasso", cycle: selection },
    });
  });
}

test("responsive light and dark layouts, FAQ keyboard, contact and legal navigation", async ({
  page,
}, testInfo) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text());
  });
  await page.route("**/api/product-event", (route) => route.fulfill({ status: 204 }));
  await page.goto("/");
  // Confirm hydration through a visible interaction before taking screenshots.
  await page.getByRole("button", { name: "Lista de material", exact: true }).click();
  await expect(page.getByText("A Agenda achou 1 atividade para a Clara")).toBeVisible();
  await page.getByRole("button", { name: "Cartaz de provas", exact: true }).click();
  await expect(page.getByText("A Agenda achou 4 atividades para a Clara")).toBeVisible();

  // Nenhum e-mail de contato na página pública: o canal é o direct.
  expect(await page.locator('a[href^="mailto:"]').count()).toBe(0);
  await expect(
    page.getByRole("link", { name: "Fale com a gente no direct do @criecomhelenaejulio" }),
  ).toHaveAttribute("href", "https://ig.me/m/criecomhelenaejulio");
  // "Quem faz" usa a foto e o texto do site da Informach, servidos daqui.
  const who = page.locator("#quem-faz");
  await expect(who.getByRole("heading", { level: 2 })).toHaveText(
    "Uma família que faz tecnologia para outras famílias.",
  );
  await expect(
    who.getByRole("img", { name: "Helena e Júlio sorrindo, lado a lado" }),
  ).toBeVisible();
  // A foto fica no fim da página e carrega quando chega perto da tela.
  await who.getByRole("img").scrollIntoViewIfNeeded();
  await expect
    .poll(() => who.getByRole("img").evaluate((img) => (img as HTMLImageElement).naturalWidth))
    .toBeGreaterThan(0);
  expect(
    await who.getByRole("img").evaluate((img) => (img as HTMLImageElement).naturalWidth),
  ).toBeGreaterThan(0);
  // Nenhum travessão no texto visível.
  expect(await page.locator("body").innerText()).not.toMatch(
    new RegExp(`[${String.fromCharCode(0x2013, 0x2014)}]`),
  );

  for (const theme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme: theme, reducedMotion: "reduce" });
    for (const width of [1440, 768, 390, 320]) {
      await page.setViewportSize({ width, height: 1000 });
      // Um "Entrar" em toda largura, no canto da barra de cima.
      await expect(
        page
          .getByRole("banner")
          .getByRole("link", { name: "Entrar", exact: true })
          .filter({ visible: true }),
      ).toHaveCount(1);
      const dimensions = await page.evaluate(() => ({
        width: innerWidth,
        scroll: document.documentElement.scrollWidth,
      }));
      expect(dimensions.scroll).toBeLessThanOrEqual(dimensions.width);
      await page.screenshot({
        path: testInfo.outputPath(`home-${theme}-${width}.png`),
        fullPage: true,
        caret: "initial",
      });
    }
  }

  // No celular, como no canvas, a barra de cima é o símbolo e "Entrar"; as
  // seções ficam na barra do computador e no rodapé.
  await page.setViewportSize({ width: 390, height: 1000 });
  await expect(page.getByRole("navigation", { name: "Seções" })).toBeHidden();
  await page.setViewportSize({ width: 1440, height: 1000 });
  await expect(page.getByRole("navigation", { name: "Seções" })).toBeVisible();

  const question = page.locator("summary").filter({ hasText: "Marcar como feito avisa a escola?" });
  await question.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByText("Feito vale só para a sua casa.", { exact: false })).toBeVisible();

  await page.getByRole("link", { name: "Privacidade", exact: true }).click();
  await page.waitForURL(/\/privacidade$/);
  await expect(page).toHaveURL(/\/privacidade$/);
  await page
    .getByRole("navigation", { name: "Navegação do rodapé" })
    .getByRole("link", { name: "Como funciona" })
    .click();
  await page.waitForURL(/\/#como-funciona$/);
  await expect(page.locator("#how-title")).toBeInViewport();
  expect(errors).toEqual([]);
});
