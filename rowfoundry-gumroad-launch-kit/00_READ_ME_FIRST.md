# RowFoundry Gumroad Relaunch — Do This in Order

This folder replaces the previous product identity. Use **only** these files
for RowFoundry 1.0.3. Do not upload or link the older release again.

## 1. Pause the old public listing first

In Gumroad, temporarily unpublish the current product while You update it.
Do not delete the product; keeping it preserves Your existing setup. Do not
share its old link while it has the former name or files.

## 2. Replace the public product identity

In the product details, use this title exactly:

**RowFoundry — Local Python & SQLite CRUD Application Generator**

Set the URL slug to `rowfoundry` if Gumroad says it is available. Update the
summary and description using
`03_COPY_AND_PASTE/GUMROAD_LISTING.md`.

## 3. Replace the storefront images

Upload these files from `02_IMAGES_UPLOAD_IN_ORDER/`:

1. `00-cover.png` as the horizontal cover.
2. `04-thumbnail.png` as the square thumbnail.
3. Add `01-record-list.png`, `02-record-form.png`, and
   `03-product-map.png` to the product description in that order.

Every image now says RowFoundry or shows a real RowFoundry demo. Do not leave
an image with the former product name.

## 4. Replace the buyer download and buyer page

In Gumroad's **Content** area:

1. Upload `01_UPLOAD_TO_GUMROAD/RowFoundry-1.0.3.zip`.
2. Upload `01_UPLOAD_TO_GUMROAD/RowFoundry-1.0.3.zip.sha256` as the optional
   technical checksum.
3. Rename the download folder **RowFoundry 1.0.3 — Download**.
4. Replace the body of the **START HERE** page with
   `03_COPY_AND_PASTE/START_HERE_PAGE_TEXT.txt`.
5. Only after the new ZIP is visible, remove the old release ZIP and checksum
   from the download folder.

Do **not** enable license keys for this source ZIP. License keys do not stop a
buyer from sharing an ordinary downloadable archive.

## 5. Update public terms

If You already made a public GitHub Gist, replace its contents with the four
files in `04_PUBLIC_TERMS_FOR_GIST/`. If You are making it now, name the Gist
`rowfoundry-terms.md` and include, in order:

1. `EULA.md`
2. `REFUND_POLICY.md`
3. `PRIVACY_NOTICE.md`
4. `SUPPORT_AND_UPDATES.md`

Keep the public Gist URL in Gumroad's required Terms field.

## 6. Last checks before publishing again

1. Preview in an incognito/private browser.
2. Check that the title, cover, thumbnail, $9.99 price, and description say
   **RowFoundry**.
3. Check the buyer Content has the RowFoundry ZIP and START HERE text.
4. Check the Terms link opens without logging in.
5. Use Gumroad's test-purchase/customer-preview flow — do not buy Your own
   product.
6. Publish, then share the new RowFoundry URL only.

## Product promise — keep this accurate

RowFoundry is a Linux-verified Python 3.11 local source product. It generates
local Python and SQLite CRUD applications with relationships, attachments, a
browser UI, and backup/restore.

It is **not** a hosted SaaS starter, public web server, no-code platform,
authenticated multi-user system, payment solution, or Windows/macOS-supported
product at this time.

If a Gumroad screen differs from these instructions, take a screenshot before
changing anything and bring it here. We can work from the exact screen.
