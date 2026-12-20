import { expect, test, type Page } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import {
  authRoutes,
  id,
  installReviewFixtures,
  org,
  publicRoutes,
  workspaceRoutes,
} from './helpers/ui-review';

test.describe.configure({ mode: 'parallel' });

async function stablePage(page: Page, route: string) {
  await page.goto(route);
  await page.waitForLoadState('networkidle');
  await expect(page.locator('h1')).toHaveCount(1);
  await expect(page.locator('h1')).toBeVisible();
  await expect(
    page.getByText('Loading workspace panel…', { exact: true }),
  ).toHaveCount(0);
  await expect(page.locator('.skeleton')).toHaveCount(0);
  if (route.startsWith(`/app/scans/${id}?`)) {
    await expect(page.getByRole('alert')).toHaveText(/Scan stopped:/);
  } else if (
    /^\/auth\/(reset-password|verify-email|accept-invite)$/.test(route)
  ) {
    await expect(page.getByRole('alert')).toHaveText(
      'Open the link from your email to continue.',
    );
  } else {
    await expect(page.getByRole('alert')).toHaveCount(0);
  }
  if (route.startsWith('/app/admin?'))
    await expect(
      page.getByRole('button', { name: 'Save controls' }),
    ).toBeVisible();
  if (route === '/status')
    await expect(page.getByRole('status')).toHaveText(
      'API, PostgreSQL and Redis are ready.',
    );
}

async function layoutIssues(page: Page) {
  return page.evaluate(() => {
    const text: {
      node: Node;
      value: string;
      left: number;
      right: number;
      top: number;
      bottom: number;
    }[] = [];
    const canvas = document.createElement('canvas').getContext('2d')!;
    const walker = document.createTreeWalker(
      document.body,
      NodeFilter.SHOW_TEXT,
    );
    let node: Node | null;
    while ((node = walker.nextNode())) {
      const element = node.parentElement;
      if (
        !element ||
        !node.textContent?.trim() ||
        element.closest(
          'script, style, svg, select, option, .sr-only, [aria-hidden="true"]',
        )
      )
        continue;
      const closedDisclosure = element.closest('details:not([open])');
      if (
        closedDisclosure &&
        !closedDisclosure.querySelector(':scope > summary')?.contains(element)
      )
        continue;
      const style = getComputedStyle(element);
      if (
        style.visibility !== 'visible' ||
        style.display === 'none' ||
        style.opacity === '0'
      )
        continue;
      const range = document.createRange();
      range.selectNodeContents(node);
      canvas.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
      const ink = canvas.measureText(node.textContent.trim());
      for (const rect of range.getClientRects()) {
        if (rect.width < 2 || rect.height < 2) continue;
        let left = rect.left,
          right = rect.right,
          top =
            rect.top + ink.fontBoundingBoxAscent - ink.actualBoundingBoxAscent,
          bottom =
            rect.top + ink.fontBoundingBoxAscent + ink.actualBoundingBoxDescent;
        for (
          let ancestor: HTMLElement | null = element;
          ancestor;
          ancestor = ancestor.parentElement
        ) {
          const css = getComputedStyle(ancestor);
          const box = ancestor.getBoundingClientRect();
          if (css.clipPath !== 'none' && box.width <= 2) {
            right = left;
            break;
          }
          if (/(auto|scroll|hidden|clip)/.test(css.overflowX)) {
            left = Math.max(left, box.left);
            right = Math.min(right, box.right);
          }
          if (/(auto|scroll|hidden|clip)/.test(css.overflowY)) {
            top = Math.max(top, box.top);
            bottom = Math.min(bottom, box.bottom);
          }
        }
        if (
          right - left <= 2 ||
          bottom - top <= 2 ||
          right <= 0 ||
          left >= innerWidth ||
          bottom <= 0
        )
          continue;
        text.push({
          node,
          value: node.textContent.trim().slice(0, 90),
          left,
          right,
          top,
          bottom,
        });
      }
    }
    const collisions: string[] = [];
    for (let a = 0; a < text.length; a++) {
      for (let b = a + 1; b < text.length; b++) {
        const first = text[a]!,
          second = text[b]!;
        // Chromium may return both the complete and ellipsized fragment for
        // the same text node. They represent one line, not overlapping labels.
        if (first.node === second.node && Math.abs(first.top - second.top) < 1)
          continue;
        if (
          Math.min(first.right, second.right) -
            Math.max(first.left, second.left) >
            2 &&
          Math.min(first.bottom, second.bottom) -
            Math.max(first.top, second.top) >
            2
        )
          collisions.push(`${first.value} / ${second.value}`);
      }
    }
    const clippedButtons = [
      ...document.querySelectorAll<HTMLElement>('button, a.button'),
    ]
      .filter((element) => {
        const box = element.getBoundingClientRect();
        if (!box.width || !box.height) return false;
        const range = document.createRange();
        for (const child of element.childNodes) {
          if (child.nodeType !== Node.TEXT_NODE || !child.textContent?.trim())
            continue;
          range.selectNodeContents(child);
          if (
            [...range.getClientRects()].some(
              (rect) =>
                rect.left < box.left - 1 ||
                rect.right > box.right + 1 ||
                rect.top < box.top - 1 ||
                rect.bottom > box.bottom + 1,
            )
          )
            return true;
        }
        return false;
      })
      .map((element) => element.textContent?.trim());
    const smallTargets = [
      ...document.querySelectorAll<HTMLElement>(
        'button:not(:disabled), summary, nav a, input:not([type="checkbox"], [type="radio"]), select',
      ),
    ]
      .filter((element) => {
        const box = element.getBoundingClientRect();
        return (
          box.width > 0 &&
          box.height > 0 &&
          getComputedStyle(element).visibility === 'visible' &&
          (box.width < 43.5 || box.height < 43.5)
        );
      })
      .map(
        (element) =>
          element.getAttribute('aria-label') ||
          element.textContent?.trim().slice(0, 70) ||
          element.tagName,
      );
    return {
      overflow: document.documentElement.scrollWidth > innerWidth,
      collisions,
      clippedButtons,
      smallTargets,
    };
  });
}

for (const width of [390, 768, 1280, 1440]) {
  test(`all frontend pages: typography, layout and accessibility at ${width}px`, async ({
    page,
  }, testInfo) => {
    test.setTimeout(360000);
    await page.setViewportSize({ width, height: 1000 });
    await page.emulateMedia({ reducedMotion: 'reduce' });
    const unexpected = await installReviewFixtures(page);
    const errors: string[] = [];
    page.on('pageerror', (error) => errors.push(error.message));
    for (const route of [
      ...publicRoutes,
      ...authRoutes,
      ...workspaceRoutes,
      '/status',
      '/missing-page',
      '/auth/missing',
      `/app/missing?organization=${org}`,
      `/app/projects/missing/path?organization=${org}`,
    ]) {
      await test.step(route, async () => {
        await stablePage(page, route);
        expect(await layoutIssues(page), route).toEqual({
          overflow: false,
          collisions: [],
          clippedButtons: [],
          smallTargets: [],
        });
        const axe = await new AxeBuilder({ page })
          .withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'])
          .analyze();
        expect(axe.violations, route).toEqual([]);
        const slug = route.split('?')[0]!.replaceAll('/', '-') || 'home';
        await page.screenshot({
          path: testInfo.outputPath(
            `${width}${slug}${route.includes('finding=') ? '-detail' : ''}.png`,
          ),
          fullPage: true,
          animations: 'disabled',
        });
      });
    }
    expect(unexpected).toEqual([]);
    expect(errors).toEqual([]);
  });
}

test('sidebar stays usable when collapsed, on mobile, and after resizing', async ({
  page,
}) => {
  await installReviewFixtures(page);
  await page.setViewportSize({ width: 1280, height: 720 });
  await stablePage(page, `/app/projects?organization=${org}`);
  await page
    .getByRole('button', { name: 'Collapse sidebar', exact: true })
    .click();
  for (const name of [
    'Getting started',
    'Projects',
    'Policy gates',
    'Scan policies',
    'Settings',
  ]) {
    const link = page
      .getByRole('navigation', { name: 'Workspace', exact: true })
      .getByRole('link', { name, exact: true });
    await expect(link).toHaveAttribute('title', name);
    await link.scrollIntoViewIfNeeded();
    const box = await link.boundingBox();
    expect(box!.width).toBeGreaterThanOrEqual(44);
  }
  expect((await layoutIssues(page)).collisions).toEqual([]);
  await page
    .getByRole('button', { name: 'Expand sidebar', exact: true })
    .click();
  await page.setViewportSize({ width: 390, height: 844 });
  const open = page.getByRole('button', { name: 'Open sidebar', exact: true });
  await open.click();
  await expect(page.getByRole('dialog')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(open).toBeFocused();
  await open.click();
  await page
    .getByRole('dialog')
    .getByRole('link', { name: 'Settings', exact: true })
    .click();
  await expect(page.getByRole('dialog')).not.toBeVisible();
  await expect(page.locator('#main')).toBeFocused();
  await open.click();
  await page.setViewportSize({ width: 1280, height: 900 });
  await expect(page.getByRole('dialog')).not.toBeVisible();
  await expect(page.locator('body')).not.toHaveCSS('overflow', 'hidden');
});

test('workspace navigation preserves the selected organization and finding links', async ({
  page,
}) => {
  await installReviewFixtures(page);
  await stablePage(
    page,
    '/app/projects?organization=90000000-0000-4000-8000-000000000001',
  );
  await page
    .getByRole('combobox', { name: 'Organization', exact: true })
    .selectOption(org);
  await page.getByRole('link', { name: 'Create project', exact: true }).click();
  await expect(page).toHaveURL(
    new RegExp(`/app/projects/new\\?organization=${org}`),
  );
  await expect(
    page.getByRole('combobox', { name: 'Organization', exact: true }),
  ).toHaveValue(org);
  await stablePage(page, `/app/findings?finding=${id}&organization=${org}`);
  await page.getByRole('link', { name: 'All findings', exact: false }).click();
  await expect(page).toHaveURL(new RegExp(`organization=${org}`));
});

for (const width of [320, 768, 1440]) {
  test(`long labels and 200% text remain usable at ${width}px`, async ({
    page,
  }) => {
    test.setTimeout(90000);
    await installReviewFixtures(page);
    await page.setViewportSize({ width, height: 1000 });
    await page.emulateMedia({ reducedMotion: 'reduce' });
    for (const route of [
      '/auth/sign-up',
      `/app/projects?organization=${org}`,
      `/app/admin?organization=${org}`,
      '/docs/getting-started',
    ]) {
      await stablePage(page, route);
      await page.evaluate(() => {
        document.documentElement.style.fontSize = '200%';
      });
      const issues = await layoutIssues(page);
      expect(issues.overflow, route).toBe(false);
      expect(issues.collisions, route).toEqual([]);
      expect(issues.clippedButtons, route).toEqual([]);
    }
  });
}

for (const width of [390, 768, 1280, 1440]) {
  test(`finding tabs and setup steps remain usable at ${width}px`, async ({
    page,
  }, testInfo) => {
    test.setTimeout(120000);
    const unexpected = await installReviewFixtures(page);
    await page.setViewportSize({ width, height: 1000 });
    await page.emulateMedia({ reducedMotion: 'reduce' });
    async function check(name: string) {
      await page.waitForLoadState('networkidle');
      expect(await layoutIssues(page), name).toEqual({
        overflow: false,
        collisions: [],
        clippedButtons: [],
        smallTargets: [],
      });
      expect(
        (await new AxeBuilder({ page }).analyze()).violations,
        name,
      ).toEqual([]);
      await page.screenshot({
        path: testInfo.outputPath(`${width}-${name}.png`),
        fullPage: true,
        animations: 'disabled',
      });
    }
    await stablePage(page, `/app/findings?finding=${id}&organization=${org}`);
    for (const name of ['Evidence', 'AI Guidance', 'History', 'Policy']) {
      await page.getByRole('tab', { name, exact: true }).click();
      await expect(page.getByRole('tabpanel')).toBeVisible();
      await check(`finding-${name.replaceAll(' ', '-')}`);
    }
    await stablePage(page, `/app/scans/new?organization=${org}`);
    await page
      .getByRole('combobox', { name: 'Target', exact: true })
      .selectOption(id);
    for (const step of ['Policy', 'Trigger & consent', 'Final review']) {
      await page.getByRole('button', { name: 'Continue', exact: true }).click();
      await expect(page.locator('[aria-current="step"]')).toContainText(step);
      await check(`scan-${step.split(' ')[0]}`);
    }
    await expect(
      page.getByRole('button', { name: 'Start scan', exact: true }),
    ).toBeEnabled();
    // Review UI only: never submit a scan or target-registration request.
    await stablePage(page, `/app/targets/new?organization=${org}`);
    await page
      .getByRole('combobox', { name: 'Project', exact: true })
      .selectOption(id);
    await page
      .getByRole('textbox', { name: 'Display name', exact: true })
      .fill('Synthetic authorized customer platform target');
    await page
      .getByRole('textbox', { name: 'Base URL', exact: true })
      .fill('https://example.invalid/customer/platform');
    await page.getByRole('button', { name: 'Continue', exact: true }).click();
    await page
      .getByRole('combobox', { name: 'Policy version', exact: true })
      .selectOption(id);
    await check('target-scope');
    await page.getByRole('button', { name: 'Continue', exact: true }).click();
    await page
      .getByRole('textbox', { name: 'Authorization declaration', exact: true })
      .fill(
        'Synthetic browser review only; no target requests are authorized or executed by this test.',
      );
    await check('target-authentication');
    await page.getByRole('button', { name: 'Continue', exact: true }).click();
    await check('target-review');
    await expect(
      page.getByRole('button', {
        name: 'Authorize and register target',
        exact: true,
      }),
    ).toBeDisabled();
    expect(unexpected).toEqual([]);
  });
}

test('layout review detects overlapping visible labels and ignores closed disclosure content', async ({
  page,
}) => {
  await page.setContent(
    '<main><span style="position:absolute;left:50px;top:50px">First visible label</span><span style="position:absolute;left:50px;top:50px">Second visible label</span><details><summary>Closed disclosure</summary><p style="position:absolute;left:50px;top:50px">Hidden content</p></details></main>',
  );
  const issues = await layoutIssues(page);
  expect(issues.collisions).toContain(
    'First visible label / Second visible label',
  );
  expect(
    issues.collisions.every((issue) => !issue.includes('Hidden content')),
  ).toBe(true);
});
