# Publish RowFoundry on Gumroad — Do This in Order

> This is a first-release checklist written for one person. You do not need a
> website before publishing.

## Before opening Gumroad

Have these files ready from the project:

- `dist/RowFoundry-1.0.3.zip` — the buyer download.
- `dist/RowFoundry-1.0.3.zip.sha256` — optional checksum download.
- `marketing/00-cover.png` — product cover.
- `marketing/01-record-list.png`, `marketing/02-record-form.png`, and
  `marketing/03-product-map.png` — images for the product description.
- `GUMROAD_LISTING.md` — copy for the title, description, FAQ, and price.
- `licenses/EULA.md`, `licenses/REFUND_POLICY.md`,
  `licenses/PRIVACY_NOTICE.md`, and `licenses/SUPPORT_AND_UPDATES.md` —
  buyer terms.

## Step 1 — Create the product

1. Sign in to Gumroad.
2. Select **New product** and choose **Digital product**.
3. Use this title:

   `RowFoundry — Local Python & SQLite CRUD Application Generator`

4. Set the price to **$9.99 USD**.
5. Upload `marketing/00-cover.png` as the cover image.
6. Paste the short description and full description from
   `GUMROAD_LISTING.md`.
7. Add the three remaining marketing images in this order: record list, record
   form, product map.

Gumroad lets You add images and video to a product description, and separately
uses a cover/thumbnail in browsing views. Keep the real screenshots close to
the first paragraph so buyers see the actual product immediately.

## Step 2 — Add downloads and buyer pages

In the product **Content** area:

1. Upload `RowFoundry-1.0.3.zip`.
2. Upload `RowFoundry-1.0.3.zip.sha256` as an optional integrity check.
3. Create a page named **Start Here** and paste the contents of
   `BUYER_QUICKSTART.md`.
4. Create a page named **Terms, refunds, and support** and paste the contents
   of the four files under `licenses/`.

Do not enable license keys for this ZIP. Gumroad license keys do not prevent a
buyer from sharing an ordinary downloadable source archive.

## Step 3 — Make the terms public before checkout

Gumroad's checkout Terms field expects a public URL. The easiest first-time
option is a public GitHub Gist:

1. Sign in at [gist.github.com](https://gist.github.com).
2. Click **New gist**.
3. Name the file `rowfoundry-terms.md`.
4. Copy and paste the full contents of `licenses/EULA.md`,
   `licenses/REFUND_POLICY.md`, `licenses/PRIVACY_NOTICE.md`, and
   `licenses/SUPPORT_AND_UPDATES.md`, in that order.
5. Choose **Create public gist**.
6. Copy the public Gist page URL.
7. In Gumroad's checkout settings, add a required **Terms** custom field and
   paste that URL.

This makes the license visible before a buyer pays. If You later make a product
website, replace the Gist URL with a page on Your own site.

## Step 4 — Set the promises exactly as written

Use these settings and claims:

- **Refund policy:** 14 calendar days; buyers request it by replying to their
  Gumroad receipt.
- **Support:** best-effort; no promised response time; receipt replies only.
- **Updates:** optional maintenance releases in 1.x, with no promised roadmap.
- **Platform claim:** Linux + Python 3.11 verified only.
- **Do not claim:** Windows support, macOS support, production hosting,
  authentication, public-server safety, SaaS billing, or no-code features.

## Step 5 — Test it before publishing

1. Preview the product page in a private/incognito browser.
2. Check that the cover and all screenshots are readable on a phone-sized
   screen.
3. Verify the Terms link opens without logging in.
4. Make a test purchase using Gumroad's customer preview/test flow.
5. Download the ZIP as a buyer and follow `BUYER_QUICKSTART.md` from a fresh
   folder.
6. Confirm the refund text and support instructions are visible.
7. Publish.

## After the first sale

- Reply to support through the receipt thread so purchase history stays with
  the conversation.
- Track the exact questions buyers ask. Those become the next quick-start
  improvements.
- Keep the first price at $9.99 until You have a few real buyers and know the
  support load.
- Do not overwrite the buyer ZIP. Publish a new version for every change.

Official Gumroad references: [adding a product](https://gumroad.com/help/article/149-adding-a-product), [checkout Terms field](https://gumroad.com/help/article/101-designing-your-product-page), and [license-key limitations](https://gumroad.com/help/article/76-license-keys.html).
