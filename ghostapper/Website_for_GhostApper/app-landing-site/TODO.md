# TODO

## Before public Google Play launch

- Replace `your.current.gmail.address@gmail.com` in `src/content/site.yaml` and `.env.example`.
- Replace `https://example.com` with the real public URL.
- Replace `AI Chat Buddy` if the final app name changes.
- Review and finalize `src/content/legal.yaml`.
- Add the real Google Play listing URL when available.
- Confirm support email is monitored.
- Run `npm run validate`.
- Run `docker compose up --build`.
- Test all public routes in a browser.

## Future implementation tasks

- Implement real contact form storage only if needed.
- Implement email provider adapter only after SMTP/API provider is selected.
- Add ad provider script only after provider/account/app IDs exist.
- Add blog/news publishing workflow only after content format is chosen.
- Add status automation only after real backend health endpoint exists.
- Add account/dashboard/admin only with real auth and access-control tests.
