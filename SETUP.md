# Setup (once)

1. **YouTube key.** In Google Cloud Console, create a project, enable "YouTube Data API v3" and create an API key.
2. **GitHub.** Create an account and a new repository. Upload everything in this folder, keeping the
   `.github/workflows/daily.yml` path. (That folder is hidden on some computers; if it does not upload,
   use "Add file > Create new file", type that path and paste the contents.)
3. **Add the key.** Repository Settings > Secrets and variables > Actions > New repository secret.
   Name it `YOUTUBE_API_KEY`. Never put the key in a file.
4. **Test it.** Actions tab > Daily videos > Run workflow. `latest.json` should fill with videos.
5. **Go live.** Connect the repository to a static host such as Cloudflare Pages or Netlify and add your
   domain. It republishes whenever the daily job saves new videos.
6. **Amazon.** Put your tag in `ASSOCIATE_TAG` near the bottom of `index.html`.
   Until then, the Amazon buttons under "Latest videos" stay hidden.

# Looking after it
- Glance at the new videos now and then. Add unwanted channels to `BLOCKED_CHANNELS` in `update.py`.
- If the job fails, GitHub shows it in the Actions tab.
